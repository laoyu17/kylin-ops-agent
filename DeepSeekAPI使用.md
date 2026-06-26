```markdown
# DeepSeek API 使用指南

## 概述
DeepSeek API 使用与 OpenAI/Anthropic 兼容的 API 格式，通过修改配置，您可以使用 OpenAI/Anthropic SDK 来访问 DeepSeek API，或使用与 OpenAI/Anthropic API 兼容的软件。

### 基础配置参数
| 参数 | 取值 |
| --- | --- |
| base_url (OpenAI 兼容) | `https://api.deepseek.com` |
| base_url (Anthropic 兼容) | `https://api.deepseek.com/anthropic` |
| api_key | 需自行申请 API Key |
| model（必填） | `deepseek-v4-flash`<br>`deepseek-v4-pro` |

## 对话 API 调用
创建 API Key 后，可通过 OpenAI 兼容格式访问 DeepSeek 模型。以下为非流式输出样例，将 `stream` 设置为 `true` 可启用流式输出。

### curl 调用示例
```bash
curl https://api.deepseek.com/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer ${DEEPSEEK_API_KEY}" \
  -d '{
        "model": "deepseek-v4-pro",
        "messages": [
          {"role": "system", "content": "You are a helpful assistant."},
          {"role": "user", "content": "Hello!"}
        ],
        "thinking": {"type": "enabled"},
        "reasoning_effort": "high",
        "stream": false
      }'
```

### Python 调用示例
```python
# 先安装 OpenAI SDK: pip3 install openai
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com"
)

response = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=[
        {"role": "system", "content": "You are a helpful assistant"},
        {"role": "user", "content": "Hello"},
    ],
    stream=False,
    reasoning_effort="high",
    extra_body={"thinking": {"type": "enabled"}}
)

print(response.choices[0].message.content)
```

> Anthropic 兼容格式的调用样例可参考 Anthropic 官方 API 文档。

## 思考模式
DeepSeek 模型支持思考模式：在输出最终回答前，模型会先生成思维链内容，以提升答案准确性。

### 开关与强度控制
| 控制项 | OpenAI 兼容格式 | Anthropic 兼容格式 |
| :--- | :--- | :--- |
| 思考模式开关 | `{"thinking": {"type": "enabled/disabled"}}` | 同左 |
| 思考强度 | `{"reasoning_effort": "high/max"}` | `{"output_config": {"effort": "high/max"}}` |

说明：
1. 思考模式默认开启（`enabled`）
2. 普通请求默认强度为 `high`；复杂 Agent 类请求（如 Claude Code、OpenCode）自动设为 `max`
3. 兼容适配：`low` / `medium` 会映射为 `high`，`xhigh` 会映射为 `max`

在 OpenAI SDK 中使用时，`thinking` 参数需通过 `extra_body` 传入：
```python
response = client.chat.completions.create(
  model="deepseek-v4-pro",
  # 其他参数
  reasoning_effort="high",
  extra_body={"thinking": {"type": "enabled"}}
)
```

### 参数限制
思考模式下，`temperature`、`top_p`、`presence_penalty`、`frequency_penalty` 参数不生效（设置不会报错，但无实际作用）。

### 返回字段与上下文规则
思维链内容通过 `reasoning_content` 字段返回，与 `content` 同级。上下文拼接规则：
- 无工具调用的轮次：后续对话无需回传 `reasoning_content`，传入会被忽略
- 有工具调用的轮次：后续所有轮次必须完整回传 `reasoning_content`，否则 API 返回 400 错误

### 非流式多轮对话示例
```python
from openai import OpenAI
client = OpenAI(api_key="<DeepSeek API Key>", base_url="https://api.deepseek.com")

# 第一轮
messages = [{"role": "user", "content": "9.11 and 9.8, which is greater?"}]
response = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=messages,
    reasoning_effort="high",
    extra_body={"thinking": {"type": "enabled"}}
)

reasoning_content = response.choices[0].message.reasoning_content
content = response.choices[0].message.content

# 第二轮
messages.append(response.choices[0].message)
messages.append({'role': 'user', 'content': "How many Rs are there in the word 'strawberry'?"})
response = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=messages,
    reasoning_effort="high",
    extra_body={"thinking": {"type": "enabled"}}
)
```

### 流式多轮对话示例
```python
from openai import OpenAI
client = OpenAI(api_key="<DeepSeek API Key>", base_url="https://api.deepseek.com")

# 第一轮
messages = [{"role": "user", "content": "9.11 and 9.8, which is greater?"}]
response = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=messages,
    stream=True,
    reasoning_effort="high",
    extra_body={"thinking": {"type": "enabled"}}
)

reasoning_content = ""
content = ""

for chunk in response:
    if chunk.choices[0].delta.reasoning_content:
        reasoning_content += chunk.choices[0].delta.reasoning_content
    else:
        content += chunk.choices[0].delta.content

# 第二轮
messages.append({"role": "assistant", "reasoning_content": reasoning_content, "content": content})
messages.append({'role': 'user', 'content': "How many Rs are there in the word 'strawberry'?"})
response = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=messages,
    stream=True,
    reasoning_effort="high",
    extra_body={"thinking": {"type": "enabled"}}
)
```

## 工具调用（Tool Calls）
### 非思考模式示例
```python
from openai import OpenAI

def send_messages(messages):
    response = client.chat.completions.create(
        model="deepseek-v4-pro",
        messages=messages,
        tools=tools
    )
    return response.choices[0].message

client = OpenAI(
    api_key="<your api key>",
    base_url="https://api.deepseek.com"
)

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get weather of a location, the user should supply a location first.",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "The city and state, e.g. San Francisco, CA"
                    }
                },
                "required": ["location"]
            }
        }
    }
]

messages = [{"role": "user", "content": "How's the weather in Hangzhou, Zhejiang?"}]
message = send_messages(messages)
print(f"User>\t {messages[0]['content']}")

tool = message.tool_calls[0]
messages.append(message)

messages.append({"role": "tool", "tool_call_id": tool.id, "content": "24℃"})
message = send_messages(messages)
print(f"Model>\t {message.content}")
```

### 思考模式示例
思考模式下的工具调用，必须在后续请求中完整回传 `reasoning_content`。

```python
import os
import json
from openai import OpenAI
from datetime import datetime

# 工具定义
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_date",
            "description": "Get the current date",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get weather of a location, the user should supply the location and date.",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {"type": "string", "description": "The city name"},
                    "date": {"type": "string", "description": "The date in format YYYY-mm-dd"}
                },
                "required": ["location", "date"]
            }
        }
    }
]

# 模拟工具实现
def get_date_mock():
    return datetime.now().strftime("%Y-%m-%d")

def get_weather_mock(location, date):
    return "Cloudy 7~13°C"

TOOL_CALL_MAP = {
    "get_date": get_date_mock,
    "get_weather": get_weather_mock
}

def run_turn(turn, messages):
    sub_turn = 1
    while True:
        response = client.chat.completions.create(
            model='deepseek-v4-pro',
            messages=messages,
            tools=tools,
            reasoning_effort="high",
            extra_body={"thinking": {"type": "enabled"}}
        )
        messages.append(response.choices[0].message)
        reasoning_content = response.choices[0].message.reasoning_content
        content = response.choices[0].message.content
        tool_calls = response.choices[0].message.tool_calls
        print(f"Turn {turn}.{sub_turn}\n{reasoning_content=}\n{content=}\n{tool_calls=}")
        
        # 无工具调用则结束本轮
        if tool_calls is None:
            break
        for tool in tool_calls:
            tool_function = TOOL_CALL_MAP[tool.function.name]
            tool_result = tool_function(**json.loads(tool.function.arguments))
            print(f"tool result for {tool.function.name}: {tool_result}\n")
            messages.append({
                "role": "tool",
                "tool_call_id": tool.id,
                "content": tool_result
            })
        sub_turn += 1
    print()

client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url=os.environ.get('DEEPSEEK_BASE_URL')
)

# 第一轮提问
turn = 1
messages = [{
    "role": "user",
    "content": "How's the weather in Hangzhou Tomorrow"
}]
run_turn(turn, messages)

# 第二轮提问
turn = 2
messages.append({
    "role": "user",
    "content": "How's the weather in Guangzhou Tomorrow"
})
run_turn(turn, messages)
```

### strict 严格模式（Beta）
strict 模式下，模型会严格遵循 Function 的 JSON Schema 输出工具调用，思考与非思考模式均可使用。

启用方式：
1. 设置 `base_url="https://api.deepseek.com/beta"` 开启 Beta 功能
2. 所有 function 定义中添加 `"strict": true`
3. 服务端会校验 Schema 合法性，不符合规范将返回错误

#### 支持的 Schema 类型
- `object`
- `string`
- `number` / `integer`
- `boolean`
- `array`
- `enum`
- `anyOf`
- `$ref` / `$def`

#### 示例：strict 模式工具定义
```json
{
    "type": "function",
    "function": {
        "name": "get_weather",
        "strict": true,
        "description": "Get weather of a location, the user should supply a location first.",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "The city and state, e.g. San Francisco, CA"
                }
            },
            "required": ["location"],
            "additionalProperties": false
        }
    }
}
```

## 多轮对话
DeepSeek `/chat/completions` 为无状态 API，服务端不保存对话上下文，每次请求需手动拼接完整历史消息。

```python
from openai import OpenAI
client = OpenAI(api_key="<DeepSeek API Key>", base_url="https://api.deepseek.com")

# 第一轮
messages = [{"role": "user", "content": "What's the highest mountain in the world?"}]
response = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=messages
)
messages.append(response.choices[0].message)
print(f"Messages Round 1: {messages}")

# 第二轮
messages.append({"role": "user", "content": "What is the second?"})
response = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=messages
)
messages.append(response.choices[0].message)
print(f"Messages Round 2: {messages}")
```

## Beta 功能
使用以下功能需将 `base_url` 设置为 `https://api.deepseek.com/beta`。

### 对话前缀续写
在 messages 末尾添加一条 `role: assistant` 的消息并设置 `"prefix": true`，模型会续写该条消息的剩余内容。

```python
from openai import OpenAI

client = OpenAI(
    api_key="<your api key>",
    base_url="https://api.deepseek.com/beta"
)

messages = [
    {"role": "user", "content": "Please write quick sort code"},
    {"role": "assistant", "content": "```python\n", "prefix": True}
]
response = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=messages,
    stop=["```"]
)
print(response.choices[0].message.content)
```

### FIM 中间补全（Fill In the Middle）
提供前缀（prompt）和后缀（suffix），模型补全中间内容，适用于代码补全等场景，最大补全长度 4K tokens。

```python
from openai import OpenAI

client = OpenAI(
    api_key="<your api key>",
    base_url="https://api.deepseek.com/beta"
)

response = client.completions.create(
    model="deepseek-v4-pro",
    prompt="def fib(a):",
    suffix="    return fib(a-1) + fib(a-2)",
    max_tokens=128
)
print(response.choices[0].text)
```

## JSON 结构化输出
设置 `response_format={"type": "json_object"}`，可强制模型输出合法 JSON 字符串。

### 使用注意
- Prompt 中必须包含 "json" 关键词，并给出 JSON 格式示例
- 合理设置 `max_tokens`，避免 JSON 内容被截断
- 存在小概率返回空内容的情况，可优化 prompt 缓解

### 示例代码
```python
import json
from openai import OpenAI

client = OpenAI(
    api_key="<your api key>",
    base_url="https://api.deepseek.com"
)

system_prompt = """
The user will provide some exam text. Please parse the "question" and "answer" and output them in JSON format. 

EXAMPLE INPUT: 
Which is the highest mountain in the world? Mount Everest.

EXAMPLE JSON OUTPUT:
{
    "question": "Which is the highest mountain in the world?",
    "answer": "Mount Everest"
}
"""

user_prompt = "Which is the longest river in the world? The Nile River."

messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": user_prompt}
]

response = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=messages,
    response_format={"type": "json_object"}
)

print(json.loads(response.choices[0].message.content))
```

## 上下文硬盘缓存
上下文硬盘缓存默认对所有用户开启，无需修改代码即可自动生效。

### 缓存规则
1. 每次请求的输入结束位置、输出结束位置会生成缓存前缀单元
2. 系统自动识别多次请求的公共前缀并落盘
3. 长文本按固定 token 间隔截取缓存前缀
4. 后续请求完整匹配缓存前缀单元时，对应部分命中缓存

### 命中统计
返回结果的 `usage` 字段包含两个统计项：
- `prompt_cache_hit_tokens`：缓存命中的 token 数量
- `prompt_cache_miss_tokens`：未命中缓存的 token 数量

### 其他说明
- 缓存仅作用于输入前缀，输出仍受随机性参数影响
- 缓存为尽力而为机制，不保证 100% 命中
- 缓存构建耗时约秒级，闲置后自动清空（周期为数小时至数天）
```