以下为整理后的文案版本。已统一标题层级、代码块语言标记，并修正原文中明显的依赖坐标、Jackson 包名、示例数值类型等笔误；实际使用时请以项目所用 Spring Boot / Jackson 版本为准。

---

# Spring Boot 对接 Kafka 实现消息队列处理

> 原创于 2026-10-29 11:00:48 发布 · 791 阅读

本文详细介绍 Spring Boot 项目对接 Apache Kafka 实现消息队列处理的完整流程，涵盖依赖引入、Kafka 基础配置、业务 Topic 与 DLT 死信 Topic 的创建、全局异常处理器设计、生产者与消费者 Service 实现，以及 DLT 死信消费者的兜底监听机制，重点突出高可靠消息投递与异常消息容错能力。

## 目录

1. 依赖安装
2. Kafka 对接配置
3. Topic 配置：业务 Topic + DLT 死信 Topic
4. 全局异常处理器：DLT 死信核心
5. 生产者 Service
6. 消费者 Service
7. DLT 死信消费者：兜底监听
8. 实现示例

---

## 一、依赖安装

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-web</artifactId>
</dependency>

<dependency>
    <groupId>org.springframework.kafka</groupId>
    <artifactId>spring-kafka</artifactId>
</dependency>

<!-- Jackson 用于 JSON 序列化 -->
<dependency>
    <groupId>com.fasterxml.jackson.core</groupId>
    <artifactId>jackson-databind</artifactId>
</dependency>
```

---
## 二、Kafka 对接配置

```yaml
spring:
  kafka:
    # Kafka 集群地址，多个节点逗号分隔：ip1:9092,ip2:9092
    bootstrap-servers: 127.0.0.1:9092
    # ===================== 生产者配置（发消息） =====================
    producer:
      # key 序列化器：消息 key 序列化为字符串
      key-serializer: org.apache.kafka.common.serialization.StringSerializer
      # 生产者已经用 ObjectMapper 转成 JSON 字符串，
      # 这里必须用 StringSerializer，不能再用 JsonSerializer（会二次序列化）
      value-serializer: org.apache.kafka.common.serialization.StringSerializer
      # acks 确认机制：
      # 0：不需要 broker 确认，最快，丢消息风险高
      # 1：leader 分区写入成功就返回（默认）
      # all：leader + 所有 follower 副本都同步完成才返回，可靠性最高，生产重要消息推荐
      acks: all
      # 发送失败最大重试次数（注意：重试会带来消息重复，业务必须幂等）
      retries: 2
    # ===================== 消费者配置（收消息） =====================
    consumer:
      # 消费组 ID，同组消费者分摊分区；不同消费组独立消费全量消息
      group-id: order-consumer-group
      # 当前消费组在 Kafka 没有 offset 记录时的策略：
      # earliest：从 topic 最开头第一条消息开始消费
      # latest：只消费配置生效之后新产生的消息（默认）
      auto-offset-reset: earliest
      # key 反序列化器
      key-deserializer: org.apache.kafka.common.serialization.StringDeserializer
      # value 反序列化器
      value-deserializer: org.apache.kafka.common.serialization.StringDeserializer
      # 是否自动提交 offset
      # true：Kafka 客户端后台自动提交，容易出现业务没处理完但 offset 已提交（丢消息）
      # false：关闭自动提交，由代码手动 ack.acknowledge() 提交 offset，可控，生产批量消费首选
      enable-auto-commit: false
      # 每次最多返回消息数量
      max-poll-records: 100
    # ===================== listener 监听器配置（消费线程、拉取行为）=====================
    listener:
      # 消费模式：SINGLE=一次消费一条；BATCH=批量拉取，一次拿到一批消息列表
      type: BATCH
      ack-mode: MANUAL
      # poll 超时时间(ms)：消费者去 broker 拉消息，如果暂时没有消息，最多阻塞等待多久返回
      poll-timeout: 3000
      # 消费并发线程数；一个线程绑定若干分区
      # 并发数不能大于 topic 分区总数
      # 比如 topic 一共 3 分区，concurrency=3，每个线程 1 个分区，达到最大并行度；
      # 大于 3 的线程会空闲
      concurrency: 3
```

---

## 三、Topic 配置：业务 Topic + DLT 死信 Topic

```java
package com.example.demo.kafka.config;

import org.apache.kafka.clients.admin.NewTopic;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class KafkaTopicConfig {

    // 业务 topic
    public static final String TOPIC_ORDER = "topic-order";

    // 死信 topic
    public static final String TOPIC_ORDER_DLT = "topic-order-dlt";

    @Bean
    public NewTopic orderTopic() {
        // topic 名，分区数，副本数
        return new NewTopic(TOPIC_ORDER, 3, (short) 1);
    }

    @Bean
    public NewTopic orderDltTopic() {
        // 分区数要和业务 topic 一致，否则 DLT 按原分区号投递会失败
        return new NewTopic(TOPIC_ORDER_DLT, 3, (short) 1);
    }
}
```

---

## 四、全局异常处理器：DLT 死信核心

```java
package com.example.demo.kafka.config;

import lombok.RequiredArgsConstructor;
import org.apache.kafka.common.TopicPartition;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.listener.CommonErrorHandler;
import org.springframework.kafka.listener.DeadLetterPublishingRecoverer;
import org.springframework.kafka.listener.DefaultErrorHandler;
import org.springframework.util.backoff.FixedBackOff;

@Configuration
@RequiredArgsConstructor
public class KafkaErrorConfig {

    private final KafkaTemplate<String, String> kafkaTemplate;

    @Bean
    public CommonErrorHandler batchErrorHandler() {
        // 重试耗尽后，消息投递到死信 topic
        DeadLetterPublishingRecoverer recoverer = new DeadLetterPublishingRecoverer(
                kafkaTemplate,
                (record, ex) -> new TopicPartition(
                        KafkaTopicConfig.TOPIC_ORDER_DLT,
                        record.partition()
                )
        );

        // 重试策略：间隔 1s，最多重试 2 次；重试 2 次还失败 -> DLT
        FixedBackOff backOff = new FixedBackOff(1000L, 2L);
        DefaultErrorHandler errorHandler = new DefaultErrorHandler(recoverer, backOff);

        // 失败记录进 DLT 后提交它的 offset，避免死信后又被重复拉取
        errorHandler.setCommitRecovered(true);

        // 指定不可重试异常
        errorHandler.addNotRetryableExceptions(IllegalArgumentException.class);

        return errorHandler;
    }
}
```

---

## 五、生产者 Service

```java
package com.example.demo.kafka.service;

import com.example.demo.kafka.config.KafkaTopicConfig;
import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import lombok.RequiredArgsConstructor;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Service;

import java.util.Map;

@Service
@RequiredArgsConstructor
public class KafkaProducer {

    private final KafkaTemplate<String, String> kafkaTemplate;
    private final ObjectMapper objectMapper;

    /**
     * 发送消息
     *
     * @param key  Kafka 消息 key
     * @param data 消息体 Map
     */
    public void sendMessage(String key, Map<String, Object> data) {
        try {
            String json = objectMapper.writeValueAsString(data);

            kafkaTemplate.send(
                    KafkaTopicConfig.TOPIC_ORDER,
                    key, // key，相同 orderId 进入同一分区，保证顺序
                    json
            ).whenComplete((result, ex) -> {
                if (ex != null) {
                    // 发送失败：落地日志、告警、补发
                    ex.printStackTrace();
                    return;
                }

                System.out.printf(
                        "发送成功, partition:%d, offset:%d%n",
                        result.getRecordMetadata().partition(),
                        result.getRecordMetadata().offset()
                );
            });
        } catch (JsonProcessingException e) {
            e.printStackTrace();
        }
    }
}
```

---

## 六、消费者 Service

```java
package com.example.demo.kafka.service;

import com.example.demo.kafka.config.KafkaTopicConfig;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import lombok.extern.slf4j.Slf4j;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.kafka.listener.BatchListenerFailedException;
import org.springframework.kafka.support.Acknowledgment;
import org.springframework.stereotype.Component;

import java.util.List;

@Slf4j
@Component
public class KafkaConsumer {

    private final ObjectMapper objectMapper;

    public KafkaConsumer(ObjectMapper objectMapper) {
        this.objectMapper = objectMapper;
    }

    @KafkaListener(
            topics = KafkaTopicConfig.TOPIC_ORDER,
            groupId = "${spring.kafka.consumer.group-id}"
    )
    public void batchConsume(List<ConsumerRecord<String, String>> records,
                             Acknowledgment ack) {
        log.info("批量拉取消息，条数：{}", records.size());

        for (int i = 0; i < records.size(); i++) {
            ConsumerRecord<String, String> record = records.get(i);

            try {
                ObjectNode jsonNode = objectMapper.readValue(
                        record.value(),
                        ObjectNode.class
                );

                // 获取消费消息
                String orderId = jsonNode.get("orderId").asText();
                Long userId = jsonNode.get("userId").asLong();
                String subject = jsonNode.get("subject").asText();
                Integer amount = jsonNode.get("amount").asInt();

                log.info(
                        "消费消息 orderId={}, userId={}, subject={}, amount={}",
                        orderId, userId, subject, amount
                );

                // ================= 你的业务代码在这里 =================
                if ("ERR-001".equals(orderId)) {
                    throw new RuntimeException("模拟业务处理失败");
                }
            } catch (Exception e) {
                log.error(
                        "批量第 {} 条失败, partition={}, offset={}",
                        i, record.partition(), record.offset(), e
                );

                // 只把失败那条交给 DefaultErrorHandler；
                // 前面已成功的会提交 offset，不会整批重放
                throw new BatchListenerFailedException("批量消费失败", e, i);
            }
        }

        ack.acknowledge();
    }
}
```

---

## 七、DLT 死信消费者：兜底监听

```java
package com.example.demo.kafka.service;

import com.example.demo.kafka.config.KafkaTopicConfig;
import lombok.extern.slf4j.Slf4j;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.kafka.support.Acknowledgment;
import org.springframework.stereotype.Component;

import java.util.List;

@Slf4j
@Component
public class KafkaDltConsumer {

    // 全局 listener.type=BATCH 且 ack-mode=MANUAL，
    // 死信监听也必须是 List + 手动 ack
    @KafkaListener(
            topics = KafkaTopicConfig.TOPIC_ORDER_DLT,
            groupId = "order-dlt-group"
    )
    public void listenDlt(List<ConsumerRecord<String, String>> records,
                          Acknowledgment ack) {
        for (ConsumerRecord<String, String> record : records) {
            log.error("===== 收到死信消息 =====");
            log.error(
                    "topic:{} , key:{} , value:{}",
                    record.topic(), record.key(), record.value()
            );
        }

        ack.acknowledge();
    }
}
```

---

## 八、实现示例

```java
package com.example.demo.controller;

import com.example.demo.kafka.service.KafkaProducer;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.HashMap;
import java.util.Map;

@RestController
@RequestMapping("/kafka")
@RequiredArgsConstructor
public class KafkaController {

    private final KafkaProducer producer;

    @GetMapping("/send")
    public String send() {
        Map<String, Object> data = new HashMap<>();

        // 消息 key
        String orderId = "xxx";
        data.put("orderId", orderId);

        // 发送的消息
        data.put("userId", 10001L);
        data.put("subject", "主题");
        data.put("amount", 100);

        producer.sendMessage(orderId, data);

        return "发送成功 orderId:" + orderId;
    }

    @GetMapping("/sendErr")
    public String sendErr() {
        Map<String, Object> data = new HashMap<>();
        data.put("orderId", "ERR-001");
        data.put("userId", 10002L);
        data.put("subject", "异常测试");
        data.put("amount", 100);

        producer.sendMessage("ERR-001", data);

        return "已发送异常测试消息";
    }
}
```

---

## 整理说明

- 原文代码块语言标记存在 `cobol`、`kotlin` 等误标，已统一为 `xml`、`yaml`、`java`。
- Kafka 依赖已按常见 Spring Kafka 坐标整理为 `org.springframework.kafka:spring-kafka`。
- Jackson 包名已统一为 `com.fasterxml.jackson.*`，异常类使用 `JsonProcessingException`。
- 示例中 `amount` 字段消费者使用 `asInt()` 读取，因此示例值已调整为数值类型。
- 其余核心配置、Topic 设计、异常重试、DLT 死信与手动 ack 逻辑保持不变。
