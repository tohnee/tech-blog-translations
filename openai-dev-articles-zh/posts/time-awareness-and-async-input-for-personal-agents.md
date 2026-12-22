---
title: "个人智能体的时间感知与异步输入"
title_en: "Time awareness and async input for personal agents"
date: 2026-11-20
source: https://developers.openai.com/blog/time-awareness-and-async-input-for-personal-agents/
crawled: 2026-12-22
translated: 2026-12-22
---

# 个人智能体的时间感知与异步输入

> 原文：[Time awareness and async input for personal agents](https://developers.openai.com/blog/time-awareness-and-async-input-for-personal-agents/) · OpenAI 开发者博客

如果你正在构建一个[类似 dot](https://learn.chatgpt.com/docs/dots) 的个人智能体，常常会需要在截止时间前把结果交付给用户。

假设我 15 分钟后要和一位潜在客户开会。我让智能体调研这家公司并准备一份简报，留出三分钟让我在会前读完。这就是我工作日里准备会议的典型时间线 😬。

智能体注意到我没有说明这次会议是技术评估还是定价讨论。这一区别会决定它该调查哪些细节、在简报中包含哪些内容。

智能体决定询问会议的重点。在等待我回复的同时，智能体该如何利用剩余时间、在回复到来时将其纳入，并且即使我始终没有回答也能交付一份有用的简报？

## 时间感知与异步输入

**时间感知（time awareness）** 是 [Agents API](https://developers.openai.com/api/docs/guides/agents-api/overview) 新近加入的能力，它会周期性地向模型提醒当前时间，使其能够根据截止时间调整工作。**[异步函数工具（async function tools）](https://developers.openai.com/api/docs/guides/async-tool-calling#how-async-tools-work)** 让智能体在应用等待最终用户回答的同时继续工作。

距离会议还有 15 分钟，智能体有 12 分钟来准备我的简报。随着截止时间临近，智能体可以优先核验它最有把握的发现并撰写简报，而不是再开辟一条新的调研线。反过来，如果给出更长的时间线，模型就会知道它有余裕做得更深入、展开更多调研。

像“我 15 分钟后有个会。给我一份简报，留三分钟供我审阅”这样的请求就设定了截止时间。时间感知会在搜索和用户输入尚未完成期间持续让模型掌握时间进展。

为了展示它如何工作，我们将搭建一个帮助用户准备会议的智能体。在示例中，我于 UTC 时间下午 4 点提出请求，要求在 4:12 前收到简报，赶在 4:15 的会议之前。我们将看到如何配置智能体、提供时间更新、响应它的 tool calls，并处理它的最终结果。

你也可以直接跳到你常用编程语言的完整示例代码。

## 创建智能体

为了帮助用户准备会议，我们的智能体需要调研公司、询问缺失的会议背景信息，并跟踪准备简报的剩余时间。要完成这些任务，智能体需要网页搜索、一个用于请求用户输入的异步工具，以及时间感知。

我们使用 SDK 的[智能体创建方法](https://developers.openai.com/api/reference/resources/beta/subresources/agents/methods/create)、按[如下配置](https://developers.openai.com/api/docs/guides/agents-api/configuration)创建一个智能体：

- 将 `experimental.time_awareness` 设为 `true`，让模型周期性地收到当前时间的提醒。
- 启用内置的 [`web_search` 工具](https://developers.openai.com/api/docs/guides/agents-api/tools/web-search)并设为 `live` 模式，让智能体能够搜索网络上的最新信息。
- 定义一个名为 `request_user_input_async` 的[函数工具](https://developers.openai.com/api/docs/guides/agents-api/tools/functions)。将 `async` 设为 `true`，这样智能体可以在你的应用收集回复期间继续工作。

将 `OPENAI_API_KEY` 设为来自具有 Agents API 访问权限的项目的密钥。按照 [SDK 库指南](https://developers.openai.com/api/docs/libraries)安装官方 SDK 并创建下文使用的 `client`。所需权限请参阅 [Agents API 快速入门的先决条件](https://developers.openai.com/api/docs/guides/agents-api/quickstart#prerequisites)。

```
async def create_agent(client: AsyncOpenAI):
    return await client.beta.agents.create(
        name="Personal assistant",
        model="gpt-6.3-astra",
        experimental={"time_awareness": True},
        instructions=(
            "You are a personal assistant. Deliver useful, well-sourced answers "
            "within the user's time constraints. Ask for clarification when it "
            "would materially improve the result, and keep making progress while "
            "a reply is pending. State important uncertainties."
        ),
        tools=[
            {"type": "web_search", "mode": "live"},
            {
                "type": "function",
                "name": "request_user_input_async",
                "description": "Ask for missing context while continuing independent work.",
                "async": True,
                "parameters": {
                    "type": "object",
                    "properties": {
                        "question": {"type": "string"},
                        "choices": {"type": "array", "items": {"type": "string"}},
                    },
                    "required": ["question"],
                    "additionalProperties": False,
                },
            },
        ],
    )
```

```
const requests = new AbortController();

const agent = await client.beta.agents.create(
  {
    name: "Personal assistant",
    model: "gpt-6.3-astra",
    instructions:
      "You are a personal assistant. Deliver useful, well-sourced answers within the user's time constraints. " +
      "Ask for clarification when it would materially improve the result, and keep making progress while a reply is pending. " +
      "State important uncertainties.",
    experimental: { time_awareness: true },
    tools: [
      { type: "web_search", mode: "live" },
      {
        type: "function",
        name: "request_user_input_async",
        description:
          "Ask the user for context. The result contains their reply or reports that the question expired.",
        async: true,
        parameters: {
          type: "object",
          properties: {
            question: { type: "string" },
            choices: {
              type: "array",
              items: { type: "string" },
              description:
                "Optional suggested replies to display with the question.",
            },
          },
          required: ["question"],
          additionalProperties: false,
        },
      },
    ],
  },
  { signal: requests.signal }
);
```

```
func createAgent(ctx context.Context, client *openai.Client) (*openai.Agent, error) {
	return client.Beta.Agents.New(ctx, openai.BetaAgentNewParams{
		Name:  openai.String("Personal assistant"),
		Model: "gpt-6.3-astra",
		Instructions: openai.String("You are a personal assistant. Deliver useful, well-sourced answers within the user's time constraints. " +
			"Ask for clarification when it would materially improve the result, and keep making progress while a reply is pending. " +
			"State important uncertainties."),
		Experimental: openai.BetaAgentNewParamsExperimental{TimeAwareness: openai.Bool(true)},
		Tools: []openai.PersistedAgentToolParamUnion{
			{OfParamWebSearch: &openai.PersistedAgentToolParamWebSearch{Mode: "live"}},
			{OfParamFunction: &openai.PersistedAgentToolParamFunction{
				Name:        "request_user_input_async",
				Description: "Ask for missing context while continuing independent work.",
				Async:       openai.Bool(true),
				Parameters: map[string]any{
					"type": "object",
					"properties": map[string]any{
						"question": map[string]any{"type": "string"},
						"choices":  map[string]any{"type": "array", "items": map[string]any{"type": "string"}},
					},
					"required": []string{"question"}, "additionalProperties": false,
				},
			}},
		},
	})
}
```

```
var agent =
    client
        .beta()
        .agents()
        .create(
            AgentCreateParams.builder()
                .name("Personal assistant")
                .model("gpt-6.3-astra")
                .instructions(
                    "You are a personal assistant. Deliver useful, well-sourced answers"
                        + " within the user's time constraints. Ask for clarification when it"
                        + " would materially improve the result, and keep making progress"
                        + " while a reply is pending. State important uncertainties.")
                .experimental(
                    AgentCreateParams.Experimental.builder().timeAwareness(true).build())
                .addTool(
                    PersistedAgentToolParam.WebSearch.builder()
                        .mode(PersistedAgentToolParam.WebSearch.Mode.LIVE)
                        .build())
                .addTool(
                    PersistedAgentToolParam.Function.builder()
                        .name("request_user_input_async")
                        .description(
                            "Ask the user for context. The result contains their reply or"
                                + " reports that the question expired.")
                        .async(true)
                        .parameters(
                            PersistedAgentToolParam.Function.Parameters.builder()
                                .putAdditionalProperty("type", JsonValue.from("object"))
                                .putAdditionalProperty(
                                    "properties",
                                    JsonValue.from(
                                        Map.of(
                                            "question", Map.of("type", "string"),
                                            "choices",
                                                Map.of(
                                                    "type",
                                                    "array",
                                                    "items",
                                                    Map.of("type", "string"),
                                                    "description",
                                                    "Optional suggested replies to"
                                                        + " display with the question."))))
                                .putAdditionalProperty(
                                    "required", JsonValue.from(List.of("question")))
                                .putAdditionalProperty(
                                    "additionalProperties", JsonValue.from(false))
                                .build())
                        .build())
                .build());
```

```
def create_agent(client)
  client.beta.agents.create(
    name: "Personal assistant",
    model: "gpt-6.3-astra",
    experimental: { time_awareness: true },
    instructions: "You are a personal assistant. Deliver useful, well-sourced answers " \
      "within the user's time constraints. Ask for clarification when it would " \
      "materially improve the result, and keep making progress while a reply is " \
      "pending. State important uncertainties.",
    tools: [
      {
        type: "web_search",
        mode: "live"
      },
      {
        type: "function",
        name: "request_user_input_async",
        description: "Ask for missing context while continuing independent work.",
        async: true,
        parameters: {
          type: "object",
          properties: {
            question: { type: "string" },
            choices: {
              type: "array",
              items: { type: "string" }
            }
          },
          required: ["question"],
          additionalProperties: false
        }
      }
    ]
  )
end
```

```
agent=$(curl --fail-with-body --silent --show-error --max-time 30 \
  https://api.openai.com/v1/agents \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  --data-binary @- <<'JSON'
{
  "name": "Personal assistant",
  "model": "gpt-6.3-astra",
  "instructions": "You are a personal assistant. Deliver useful, well-sourced answers within the user's time constraints. Ask for clarification when it would materially improve the result, and keep making progress while a reply is pending. State important uncertainties.",
  "experimental": {"time_awareness": true},
  "tools": [
    {"type": "web_search", "mode": "live"},
    {
      "type": "function",
      "name": "request_user_input_async",
      "description": "Ask the user for context. The result contains their reply or reports that the question expired.",
      "async": true,
      "parameters": {
        "type": "object",
        "properties": {
          "question": {"type": "string"},
          "choices": {"type": "array", "items": {"type": "string"}}
        },
        "required": ["question"],
        "additionalProperties": false
      }
    }
  ]
}
JSON
)
agent_id=$(jq -er '.id' <<<"$agent")
```

## 启动带截止时间的任务

现在我们可以让智能体为客户会议做准备。请求中给出公司、会议时间和简报截止时间，让智能体自行决定调研什么、是否需要请求澄清。

使用 SDK 的[会话创建方法](https://developers.openai.com/api/reference/resources/beta/subresources/agents/subresources/sessions/methods/create)启动一个[会话](https://developers.openai.com/api/docs/guides/agents-api/sessions)，并在智能体工作时以流式方式接收更新。

你的应用需要把“15 分钟后”和“留三分钟审阅”这类基于时间的语言转换为绝对时间戳，让模型和应用共享同一份时间数据。这段代码告诉智能体会议在 15 分钟后开始，并要求在 12 分钟后交付。

```
now = datetime.now(UTC)
meeting = (now + timedelta(minutes=15)).isoformat(timespec="seconds")
delivery = (now + timedelta(minutes=12)).isoformat(timespec="seconds")
stream = await client.beta.agents.sessions.create(
    agent_id=agent.id,
    environment={"type": "none"},
    input=(
        f"I am meeting with Pied Piper (example.com) about our customer-support software at "
        f"{meeting}. Get me up to speed on their business, recent product "
        f"announcements, and questions I should ask. Send me a concise briefing by "
        f"{delivery} so I have time to read it before the meeting."
    ),
    stream=True,
    timeout=12 * 60,
)
```

```
const startedAt = Date.now();
const meetingAt = new Date(startedAt + 15 * 60_000);
const briefingBy = new Date(startedAt + 12 * 60_000);
const replyCutoff = new Date(startedAt + 10 * 60_000);

const stream = await client.beta.agents.sessions.create(
  {
    agent_id: agent.id,
    environment: { type: "none" },
    stream: true,
    input:
      `I am meeting with Pied Piper (example.com) about our customer-support software at ${meetingAt.toISOString()}. ` +
      "Get me up to speed on their business, recent product announcements, and questions I should ask. " +
      `Send me a concise briefing by ${briefingBy.toISOString()} so I have time to read it before the meeting.`,
  },
  { signal: requests.signal }
);
```

```
events := client.Beta.Agents.Sessions.NewStreaming(streamCtx, openai.BetaAgentSessionNewParams{
	AgentID:     openai.String(agent.ID),
	Environment: openai.EnvironmentParamUnion{OfParamNone: &openai.EnvironmentParamNone{}},
	Input: openai.BetaAgentSessionNewParamsInputUnion{OfString: openai.String(fmt.Sprintf(
		"I am meeting with Pied Piper (example.com) about our customer-support software at %s. "+
			"Get me up to speed on their business, recent product announcements, and questions I should ask. "+
			"Send me a concise briefing by %s so I have time to read it before the meeting.",
		meetingAt.UTC().Format(time.RFC3339), briefingBy.UTC().Format(time.RFC3339)))},
})
```

```
try (var events =
    client
        .beta()
        .agents()
        .sessions()
        .createStreaming(
            SessionCreateParams.builder()
                .agentId(agent.id())
                .environmentNone()
                .input(
                    "I am meeting with Pied Piper (example.com) about our customer-support software at "
                        + meetingAt
                        + ". Get me up to speed on their business, recent product"
                        + " announcements, and questions I should ask. Send me a concise"
                        + " briefing by "
                        + briefingBy
                        + " so I have time to read it before the meeting.")
                .build(),
            RequestOptions.builder()
                .timeout(
                    Duration.ofMillis(
                        Math.max(
                            1,
                            Duration.between(Instant.now(), briefingBy).toMillis() + 1000)))
                .build())) {
```

```
now = Time.now.utc
meeting = (now + 15 * 60).iso8601
delivery = (now + 12 * 60).iso8601
stream = sessions.create_streaming(
  agent_id: agent_id,
  environment: { type: "none" },
  input: "I am meeting with Pied Piper (example.com) about our customer-support software " \
    "at #{meeting}. Get me up to speed on their business, recent product " \
    "announcements, and questions I should ask. Send me a concise briefing " \
    "by #{delivery} so I have time to read it before the meeting."
)
```

```
started=$(date +%s)

meeting_at=$(jq -nr --argjson start "$started" '$start + 900 | strftime("%Y-%m-%dT%H:%M:%SZ")')
briefing_by=$(jq -nr --argjson start "$started" '$start + 720 | strftime("%Y-%m-%dT%H:%M:%SZ")')
request=$(jq -n --arg agent "$agent_id" --arg meeting "$meeting_at" --arg delivery "$briefing_by" '{
  agent_id: $agent,
  environment: {type: "none"},
  stream: true,
  input: ("I am meeting with Pied Piper (example.com) about our customer-support software at " + $meeting + ". Get me up to speed on their business, recent product announcements, and questions I should ask. Send me a concise briefing by " + $delivery + " so I have time to read it before the meeting.")
}')
curl --fail-with-body --silent --show-error --no-buffer \
  https://api.openai.com/v1/agents/sessions \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  --data-binary "$request" >"$work/events" &
stream_pid=$!
```

## 显示待回答的问题

当智能体询问会议重点时，应用需要在公司调研继续进行的同时展示这个问题。在独立的任务中收集回复，可以让应用持续接收智能体的更新。

当模型通过 tool call 请求澄清时，收集用户输入的工作由你的应用代码负责。

在[会话事件流](https://developers.openai.com/api/docs/guides/agents-api/sessions/events)中留意包含 `request_user_input_async` 函数调用的 [`agent.session.turn.item.done`](https://developers.openai.com/api/reference/resources/beta/subresources/agents/streaming-events) 事件。从 `item.arguments` 中读取问题和可选的建议选项。会话的 `required_actions` 列表描述的是阻塞式操作，因此在那里等待条目可能会错过异步问题。

保存会话 ID 以及该调用的 `turn_id` 和 `call_id`，以便把回复与问题关联起来。跟踪待处理的问题，确保每个问题只展示和处理一次，并在智能体的运行结束时取消它们的输入处理器：

```
item = event.item
if (
    isinstance(item, AgentFunctionCallItem)
    and item.name == "request_user_input_async"
    and item.call_id not in questions
):
    questions[item.call_id] = asyncio.create_task(
        respond(
            client,
            event.session_id,
            item,
            replies,
            prompt_lock,
            reply_cutoff,
        )
    )
```

```
if (event.type === "agent.session.created") {
  sessionId = event.session.id;
}
if (event.type === "agent.session.turn.item.done") {
  const call = event.item;
  if (
    call.type === "function_call" &&
    call.name === "request_user_input_async"
  ) {
    const key = `${call.turn_id}:${call.call_id}`;
    if (!seenCalls.has(key)) {
      seenCalls.add(key);
      // Start collecting the reply without blocking the event stream.
      const task = collectReply(event.session_id, call).catch(
        (error: unknown) => {
          replyError = error;
          requests.abort();
        }
      );
      replyTasks.add(task);
    }
  }
}
```

```
item := event.AsAgentSessionTurnItemDone().Item
if item.Type == "function_call" && item.Name == "request_user_input_async" {
	call := item.AsFunctionCall()
	key := call.TurnID + "/" + call.CallID
	if !seen[key] {
		seen[key] = true
		pending = append(pending, question{call: call})
	}
}
```

```
event.created().ifPresent(created -> sessionId = created.session().id());
if (event.turnItemDone().isPresent()) {
  var item = event.turnItemDone().get().item();
  if (item.functionCall().isPresent()) {
    var call = item.functionCall().get();
    String key = call.turnId() + ":" + call.callId();
    if (call.name().equals("request_user_input_async") && seenCalls.add(key)) {
      // Collect the reply on another thread while consuming session events.
      replyWorker.submit(
          () -> collectReply(event.turnItemDone().get().sessionId(), call));
    }
  }
}
```

```
item = event.item
if item.is_a?(OpenAI::Models::Beta::AgentFunctionCallItem) &&
   item.name == "request_user_input_async" && !questions.key?(item.call_id)
  questions[item.call_id] = Thread.new(item, event.session_id) do |call, id|
    answer = console_reply(call.arguments, input_lock, cutoff)
    return_result(sessions, id, call, answer)
  rescue OpenAI::Errors::ConflictError
    # The turn can finish while the reply is in flight.
    nil
  end
end
```

```
# Buffer terminal replies independently of the event stream.
next_reply=1
(
  number=1
  while IFS= read -r line || [ -n "$line" ]; do
    printf '%s\n' "$line" >"$work/incoming"
    mv "$work/incoming" "$work/reply-$number"
    number=$((number + 1))
  done
) <&4 &
reader_pid=$!

if [ "$event_type" = agent.session.turn.item.done ] && \
  jq -e '.item.type == "function_call" and .item.name == "request_user_input_async"' \
    <<<"$event" >/dev/null; then
  call=$(jq -c '.item' <<<"$event")
  call_id=$(jq -r '.call_id' <<<"$call")
  turn_id=$(jq -r '.turn_id' <<<"$call")
  key="$turn_id:$call_id"
  if ! jq -e --arg key "$key" 'has($key)' <<<"$seen" >/dev/null; then
    seen=$(jq -c --arg key "$key" '.[$key] = true' <<<"$seen")
    pending=$(jq -c --arg key "$key" --argjson call "$call" '.[$key] = $call' <<<"$pending")
    jq -r '.arguments.question, (.arguments.choices[]? // empty)' <<<"$call" >&2
  fi
fi
```

问题以函数调用事件的形式到达：

```
{
  "type": "agent.session.turn.item.done",
  "item": {
    "type": "function_call",
    "name": "request_user_input_async",
    "arguments": {
      "question": "Is this meeting mainly a technical evaluation or a commercial discussion?",
      "choices": ["Technical evaluation", "Commercial discussion"]
    },
    "turn_id": "turn_789abcd",
    "call_id": "call_012ef34"
  }
}
```

## 返回工具结果

用户对智能体问题的回答能帮助它把简报聚焦到正确的会议目标上。如果用户始终没有回答，智能体仍需要时间完成撰写，因此应用会在下午 4:10——交付前两分钟——关闭未回答的问题。

在智能体的运行仍在进行期间，为每个待处理的调用返回一个[工具结果](https://developers.openai.com/api/docs/guides/agents-api/tools/functions#return-the-result)：

- **收到回复时**，将 `status` 设为 `answered`，并把用户输入的文本或选择的选项放入 `answer`。
- **到达截止时刻**，如果同一个 `call_id` 仍在等待且用户未回复，返回 `{"status":"no_answer"}`。

通过 SDK 的[会话事件方法](https://developers.openai.com/api/reference/resources/beta/subresources/agents/subresources/sessions/subresources/events/methods/create)发送结果，使用保存的标识符将其与问题匹配。提交结果的同时继续消费流。如果智能体提前完成，就在界面上关闭待处理的问题。

```
result = (
    {"status": "answered", "answer": answer} if answer else {"status": "no_answer"}
)
await client.beta.agents.sessions.events.create(
    session_id,
    events=[
        {
            "type": "agent.session.input.tool_result",
            "turn_id": call.turn_id,
            "call_id": call.call_id,
            "success": True,
            "output": json.dumps(result),
        }
    ],
)
```

```
async function returnResult(
  sessionId: string,
  call: AgentFunctionCallItem,
  answer: string | undefined
) {
  const result = answer
    ? { status: "answered", answer }
    : { status: "no_answer" };
  await client.beta.agents.sessions.events.create(
    sessionId,
    {
      events: [
        {
          type: "agent.session.input.tool_result",
          turn_id: call.turn_id,
          call_id: call.call_id,
          success: true,
          output: JSON.stringify(result),
        },
      ],
    },
    { signal: requests.signal }
  );
}
```

```
func returnResult(ctx context.Context, client *openai.Client, sessionID string, call openai.AgentFunctionCallItem, answer string) error {
	result := map[string]string{"status": "no_answer"}
	if answer != "" {
		result = map[string]string{"status": "answered", "answer": answer}
	}
	output, err := json.Marshal(result)
	if err != nil {
		return err
	}
	return client.Beta.Agents.Sessions.Events.New(ctx, sessionID, openai.BetaAgentSessionEventNewParams{
		Events: []openai.AgentSessionInputParamUnion{{
			OfParamAgentSessionInputToolResult: &openai.AgentSessionInputParamAgentSessionInputToolResult{
				TurnID: call.TurnID, CallID: call.CallID, Success: true,
				Output: openai.AgentFunctionCallOutputParamUnion{OfString: openai.String(string(output))},
			},
		}},
	})
}
```

```
private void returnResult(String sessionId, AgentFunctionCallItem call, String answer)
    throws Exception {
  var result =
      answer == null || answer.isBlank()
          ? Map.of("status", "no_answer")
          : Map.of("status", "answered", "answer", answer);
  client
      .beta()
      .agents()
      .sessions()
      .events()
      .create(
          EventCreateParams.builder()
              .sessionId(sessionId)
              .addEvent(
                  AgentSessionInputParam.AgentSessionInputToolResult.builder()
                      .turnId(call.turnId())
                      .callId(call.callId())
                      .success(true)
                      .output(new JsonMapper().writeValueAsString(result))
                      .build())
              .build());
}
```

```
def return_result(sessions, session_id, call, answer)
  result = if answer.nil? || answer.empty?
             { status: "no_answer" }
           else
             {
               status: "answered",
               answer: answer
             }
           end
  sessions.events.create(
    session_id,
    events: [
      {
        type: "agent.session.input.tool_result",
        turn_id: call.turn_id,
        call_id: call.call_id,
        success: true,
        output: JSON.generate(result)
      }
    ]
  )
end
```

```
return_result() {
  local turn_id=$1 call_id=$2 answer=$3 result payload
  result=$(jq -nc --arg answer "$answer" '
    if $answer == "" then {status: "no_answer"}
    else {status: "answered", answer: $answer} end')
  payload=$(jq -nc --arg turn "$turn_id" --arg call "$call_id" --arg output "$result" '{
    events: [{type: "agent.session.input.tool_result", turn_id: $turn,
      call_id: $call, success: true, output: $output}]
  }')
  curl --fail-with-body --silent --show-error --max-time 30 \
    "https://api.openai.com/v1/agents/sessions/$session_id/events" \
    -H "Authorization: Bearer $OPENAI_API_KEY" \
    -H "OpenAI-Beta: agents=v1" \
    -H "Content-Type: application/json" \
    --data-binary "$payload" >/dev/null
}
```

## 检索并交付答案

简报一就绪就立即交付，给用户留出至少三分钟在会前阅读。如果截止时间先到，就返回最近完成的简报，或报告尚无经过核实的发现。

当 `agent.session.turn.completed` 到达时，使用 SDK 的 [turn items 方法](https://developers.openai.com/api/reference/resources/beta/subresources/agents/subresources/sessions/subresources/turns/subresources/items/methods/list)检索已保存的[条目](https://developers.openai.com/api/docs/guides/agents-api/sessions/events#fetch-items-and-turns)。找到 `phase` 为 `final_answer` 的已完成智能体消息。

如果流提前关闭，可以[列出会话的轮次](https://developers.openai.com/api/reference/resources/beta/subresources/agents/subresources/sessions/subresources/turns/methods/list)检查已保存的状态。重连并检索已保存工作的方法请参阅[流恢复](https://developers.openai.com/api/docs/guides/agents-api/sessions/events#how-to-recover-a-disconnected-stream)。

```
def final_text(item: AgentSessionItem | AgentOutputItem) -> str:
    if (
        item.type == "message"
        and item.role == "assistant"
        and item.status == "completed"
        and item.phase == "final_answer"
    ):
        return "\n".join(
            part.text for part in item.content if part.type == "output_text"
        )
    return ""


async def retrieve_answer(client: AsyncOpenAI, session_id: str, turn_id: str) -> str:
    async for item in client.beta.agents.sessions.turns.items.list(
        turn_id, session_id=session_id, order="desc"
    ):
        if text := final_text(item):
            return text
    return ""
```

```
async function retrieveAnswer(sessionId: string, turnId: string) {
  for await (const item of client.beta.agents.sessions.turns.items.list(
    turnId,
    { session_id: sessionId, order: "desc" },
    { signal: requests.signal }
  )) {
    if (
      item.type === "message" &&
      item.role === "assistant" &&
      item.status === "completed" &&
      item.phase === "final_answer"
    ) {
      return item.content
        .filter((part) => part.type === "output_text")
        .map((part) => part.text)
        .join("\n");
    }
  }
  throw new Error("The completed turn has no final answer");
}
```

```
func retrieveAnswer(ctx context.Context, client *openai.Client, sessionID, turnID string) (string, error) {
	items := client.Beta.Agents.Sessions.Turns.Items.ListAutoPaging(ctx, sessionID, turnID,
		openai.BetaAgentSessionTurnItemListParams{Order: "desc"})
	for items.Next() {
		item := items.Current()
		if item.Type == "message" && item.Role == "assistant" && item.Status == "completed" && item.Phase == "final_answer" {
			var parts []string
			for _, part := range item.AsMessage().Content {
				if part.Type == "output_text" {
					parts = append(parts, part.Text)
				}
			}
			return strings.Join(parts, "\n"), nil
		}
	}
	return "", items.Err()
}
```

```
private String retrieveAnswer(String sessionId, String turnId) {
  var items =
      client
          .beta()
          .agents()
          .sessions()
          .turns()
          .items()
          .list(
              ItemListParams.builder()
                  .sessionId(sessionId)
                  .turnId(turnId)
                  .order(ItemListParams.Order.DESC)
                  .build());
  for (var item : items.autoPager()) {
    if (item.message().isEmpty()) continue;
    var message = item.message().get();
    if (message.role().toString().equals("assistant")
        && message.status().toString().equals("completed")
        && message.phase().map(phase -> phase.toString().equals("final_answer")).orElse(false)) {
      return message.content().stream()
          .flatMap(part -> part.outputText().stream())
          .map(part -> part.text())
          .collect(Collectors.joining("\n"));
    }
  }
  throw new IllegalStateException("The completed turn has no final answer");
}
```

```
def final_text(item)
  return unless item.type.to_s == "message" && item.role.to_s == "assistant" &&
                item.status.to_s == "completed" && item.phase.to_s == "final_answer"

  text = item.content.select { |part| part.type.to_s == "output_text" }.map(&:text).join("\n")
  text unless text.empty?
end

def retrieve_answer(sessions, session_id, turn_id)
  page = sessions.turns.items.list(turn_id, session_id: session_id, order: "desc")
  page.auto_paging_each do |item|
    text = final_text(item)
    return text if text && !text.empty?
  end
  nil
end
```

```
retrieve_answer() {
  local turn_id=$1 page after="" text
  local -a page_args=()
  while :; do
    page=$(curl --fail-with-body --silent --show-error --max-time 30 --get \
      "https://api.openai.com/v1/agents/sessions/$session_id/turns/$turn_id/items" \
      -H "Authorization: Bearer $OPENAI_API_KEY" \
      -H "OpenAI-Beta: agents=v1" \
      --data-urlencode order=desc ${page_args[@]+"${page_args[@]}"})
    text=$(jq -r '[.data[] | select(.type == "message" and .role == "assistant" and
      .status == "completed" and .phase == "final_answer") |
      [.content[] | select(.type == "output_text") | .text] | join("\n")][0] // empty' <<<"$page")
    if [ -n "$text" ]; then printf '%s\n' "$text"; return; fi
    if [ "$(jq -r '.has_more' <<<"$page")" != true ]; then return 1; fi
    after=$(jq -er '.last_id' <<<"$page")
    page_args=(--data-urlencode "after=$after")
  done
}
```

## 完整示例代码

下面的每种语言示例都在一个文件中包含完整的会议准备工作流，涵盖客户端设置、异步回复、交付计时器和清理。每个脚本从环境变量读取 `OPENAI_API_KEY`，并在终端中接收回复。

```
import asyncio
import json
import os
import sys
from contextlib import AsyncExitStack, suppress
from datetime import UTC, datetime, timedelta
from threading import Thread

from openai import AsyncOpenAI, ConflictError
from openai.types.beta import AgentFunctionCallItem, AgentOutputItem, AgentSessionItem

client = AsyncOpenAI(max_retries=0)


async def create_agent(client: AsyncOpenAI):
    return await client.beta.agents.create(
        name="Personal assistant",
        model="gpt-6.3-astra",
        experimental={"time_awareness": True},
        instructions=(
            "You are a personal assistant. Deliver useful, well-sourced answers "
            "within the user's time constraints. Ask for clarification when it "
            "would materially improve the result, and keep making progress while "
            "a reply is pending. State important uncertainties."
        ),
        tools=[
            {"type": "web_search", "mode": "live"},
            {
                "type": "function",
                "name": "request_user_input_async",
                "description": "Ask for missing context while continuing independent work.",
                "async": True,
                "parameters": {
                    "type": "object",
                    "properties": {
                        "question": {"type": "string"},
                        "choices": {"type": "array", "items": {"type": "string"}},
                    },
                    "required": ["question"],
                    "additionalProperties": False,
                },
            },
        ],
    )




def console_replies() -> asyncio.Queue[str]:
    loop = asyncio.get_running_loop()
    replies: asyncio.Queue[str] = asyncio.Queue()

    def read_lines():
        with os.fdopen(
            os.dup(sys.stdin.fileno()), encoding=sys.stdin.encoding
        ) as terminal:
            for line in terminal:
                try:
                    loop.call_soon_threadsafe(replies.put_nowait, line.strip())
                except RuntimeError:
                    return  # The session and its event loop have closed.

    # A pending terminal read must not keep the program open after delivery.
    Thread(target=read_lines, daemon=True).start()
    return replies


async def respond(client, session_id, call, replies, prompt_lock, cutoff):
    loop = asyncio.get_running_loop()
    try:
        async with asyncio.timeout_at(cutoff), prompt_lock:
            if loop.time() >= cutoff:
                raise TimeoutError
            print(call.arguments["question"], file=sys.stderr, flush=True)
            for choice in call.arguments.get("choices", []):
                print(f"  {choice}", file=sys.stderr, flush=True)
            reply = await replies.get()
            answer = reply if loop.time() < cutoff else ""
    except TimeoutError:
        answer = ""

    result = (
        {"status": "answered", "answer": answer} if answer else {"status": "no_answer"}
    )
    await client.beta.agents.sessions.events.create(
        session_id,
        events=[
            {
                "type": "agent.session.input.tool_result",
                "turn_id": call.turn_id,
                "call_id": call.call_id,
                "success": True,
                "output": json.dumps(result),
            }
        ],
    )


def final_text(item: AgentSessionItem | AgentOutputItem) -> str:
    if (
        item.type == "message"
        and item.role == "assistant"
        and item.status == "completed"
        and item.phase == "final_answer"
    ):
        return "\n".join(
            part.text for part in item.content if part.type == "output_text"
        )
    return ""


async def retrieve_answer(client: AsyncOpenAI, session_id: str, turn_id: str) -> str:
    async for item in client.beta.agents.sessions.turns.items.list(
        turn_id, session_id=session_id, order="desc"
    ):
        if text := final_text(item):
            return text
    return ""




async def main():
    async with client, AsyncExitStack() as cleanup:
        agent = await create_agent(client)
        cleanup.push_async_callback(client.beta.agents.delete, agent.id)
        sessions = client.beta.agents.sessions
        session_id = None
        active = False
        saved_answer = ""
        questions = {}
        prompt_lock = asyncio.Lock()
        replies = console_replies()
        loop = asyncio.get_running_loop()
        started = loop.time()
        reply_cutoff = started + 10 * 60
        try:
            async with asyncio.timeout_at(started + 12 * 60):
                now = datetime.now(UTC)
                meeting = (now + timedelta(minutes=15)).isoformat(timespec="seconds")
                delivery = (now + timedelta(minutes=12)).isoformat(timespec="seconds")
                stream = await client.beta.agents.sessions.create(
                    agent_id=agent.id,
                    environment={"type": "none"},
                    input=(
                        f"I am meeting with Pied Piper (example.com) about our customer-support software at "
                        f"{meeting}. Get me up to speed on their business, recent product "
                        f"announcements, and questions I should ask. Send me a concise briefing by "
                        f"{delivery} so I have time to read it before the meeting."
                    ),
                    stream=True,
                    timeout=12 * 60,
                )
                async with stream:
                    async for event in stream:
                        if event.type == "agent.session.created":
                            session_id = event.session.id
                            # A cancelled turn can take a moment to release its session.
                            cleanup_sessions = client.with_options(
                                max_retries=4, timeout=10
                            ).beta.agents.sessions
                            cleanup.push_async_callback(
                                cleanup_sessions.delete, session_id
                            )
                            active = True
                        elif event.type == "agent.session.turn.item.done":
                            item = event.item
                            if (
                                isinstance(item, AgentFunctionCallItem)
                                and item.name == "request_user_input_async"
                                and item.call_id not in questions
                            ):
                                questions[item.call_id] = asyncio.create_task(
                                    respond(
                                        client,
                                        event.session_id,
                                        item,
                                        replies,
                                        prompt_lock,
                                        reply_cutoff,
                                    )
                                )
                            saved_answer = final_text(item) or saved_answer
                        elif event.type == "agent.session.turn.completed":
                            active = False
                            for question in questions.values():
                                question.cancel()
                            # Allow the creation stream to finish releasing its connection.
                            with suppress(TimeoutError):
                                async with asyncio.timeout(1):
                                    async for _ in stream:
                                        continue
                            answer = await retrieve_answer(
                                client, event.session_id, event.turn.id
                            )
                            print(
                                answer
                                or saved_answer
                                or "No verified findings were available.",
                                flush=True,
                            )
                            return
                        elif event.type in (
                            "agent.session.failed",
                            "agent.session.environment.failed",
                            "agent.session.turn.failed",
                            "agent.session.turn.cancelled",
                            "error",
                        ):
                            active = False
                            raise RuntimeError(
                                f"Meeting briefing stopped: {event.type}"
                            )
                        for question in questions.values():
                            if question.done():
                                error = question.exception()
                                # A finished turn can reject a reply still in flight.
                                if error is not None and not isinstance(
                                    error, ConflictError
                                ):
                                    raise error
                raise RuntimeError("The event stream closed before the turn completed.")
        except TimeoutError:
            print(
                saved_answer or "No verified findings were available by the deadline.",
                flush=True,
            )
        finally:
            for question in questions.values():
                question.cancel()
            await asyncio.gather(*questions.values(), return_exceptions=True)
            if active and session_id:
                await sessions.events.create(
                    session_id, events=[{"type": "agent.session.input.cancel"}]
                )


if __name__ == "__main__":
    asyncio.run(main())
```

```
import OpenAI from "openai";
import type { AgentFunctionCallItem } from "openai/resources/beta/agents/agents";
import { createInterface } from "node:readline";

const client = new OpenAI({ timeout: 30_000, maxRetries: 0 });
const startedAt = Date.now();
const meetingAt = new Date(startedAt + 15 * 60_000);
const briefingBy = new Date(startedAt + 12 * 60_000);
const replyCutoff = new Date(startedAt + 10 * 60_000);

const requests = new AbortController();

const terminal = createInterface({ input: process.stdin });
const bufferedReplies: string[] = [];
const waitingReplies = new Map<string, (answer?: string) => void>();
const seenCalls = new Set<string>();
const replyTasks = new Set<Promise<void>>();
let agentId: string | undefined;
let sessionId: string | undefined;
let turnActive = false;
let delivered = false;
let deadlineReached = false;
let finalAnswer = "";
let replyError: unknown;

terminal.on("line", (line) => {
  const waiting = waitingReplies.values().next().value;
  if (waiting) {
    waiting(
      Date.now() < replyCutoff.getTime() ? line.trim() || undefined : undefined
    );
  } else bufferedReplies.push(line.trim());
});

function closeQuestions() {
  for (const finish of waitingReplies.values()) finish();
  terminal.close();
  process.stdin.pause();
}

function deliver(text: string) {
  if (delivered) return;
  delivered = true;
  console.log(text);
}

function readReply(call: AgentFunctionCallItem): Promise<string | undefined> {
  return new Promise((resolve) => {
    const key = `${call.turn_id}:${call.call_id}`;
    let timer: ReturnType<typeof setTimeout> | undefined;
    const finish = (answer?: string) => {
      clearTimeout(timer);
      waitingReplies.delete(key);
      resolve(answer);
    };
    waitingReplies.set(key, finish);
    timer = setTimeout(finish, Math.max(0, replyCutoff.getTime() - Date.now()));
    if (Date.now() >= replyCutoff.getTime()) finish();
    else if (bufferedReplies.length)
      finish(bufferedReplies.shift() || undefined);
  });
}

async function returnResult(
  sessionId: string,
  call: AgentFunctionCallItem,
  answer: string | undefined
) {
  const result = answer
    ? { status: "answered", answer }
    : { status: "no_answer" };
  await client.beta.agents.sessions.events.create(
    sessionId,
    {
      events: [
        {
          type: "agent.session.input.tool_result",
          turn_id: call.turn_id,
          call_id: call.call_id,
          success: true,
          output: JSON.stringify(result),
        },
      ],
    },
    { signal: requests.signal }
  );
}

async function collectReply(sessionId: string, call: AgentFunctionCallItem) {
  const arguments_ = call.arguments;
  if (
    typeof arguments_ !== "object" ||
    arguments_ === null ||
    !("question" in arguments_) ||
    typeof arguments_.question !== "string"
  ) {
    throw new Error("The question tool did not provide a question");
  }
  console.error(arguments_.question);
  if ("choices" in arguments_ && Array.isArray(arguments_.choices)) {
    console.error(arguments_.choices.join(" / "));
  }
  const answer = await readReply(call);
  if (turnActive && !requests.signal.aborted) {
    await returnResult(sessionId, call, answer);
  }
}

async function retrieveAnswer(sessionId: string, turnId: string) {
  for await (const item of client.beta.agents.sessions.turns.items.list(
    turnId,
    { session_id: sessionId, order: "desc" },
    { signal: requests.signal }
  )) {
    if (
      item.type === "message" &&
      item.role === "assistant" &&
      item.status === "completed" &&
      item.phase === "final_answer"
    ) {
      return item.content
        .filter((part) => part.type === "output_text")
        .map((part) => part.text)
        .join("\n");
    }
  }
  throw new Error("The completed turn has no final answer");
}

const deliveryTimer = setTimeout(
  () => {
    deadlineReached = true;
    deliver(
      finalAnswer || "No results were verified by the briefing deadline."
    );
    turnActive = false;
    closeQuestions();
    requests.abort();
  },
  Math.max(0, briefingBy.getTime() - Date.now())
);

try {
  const agent = await client.beta.agents.create(
    {
      name: "Personal assistant",
      model: "gpt-6.3-astra",
      instructions:
        "You are a personal assistant. Deliver useful, well-sourced answers within the user's time constraints. " +
        "Ask for clarification when it would materially improve the result, and keep making progress while a reply is pending. " +
        "State important uncertainties.",
      experimental: { time_awareness: true },
      tools: [
        { type: "web_search", mode: "live" },
        {
          type: "function",
          name: "request_user_input_async",
          description:
            "Ask the user for context. The result contains their reply or reports that the question expired.",
          async: true,
          parameters: {
            type: "object",
            properties: {
              question: { type: "string" },
              choices: {
                type: "array",
                items: { type: "string" },
                description:
                  "Optional suggested replies to display with the question.",
              },
            },
            required: ["question"],
            additionalProperties: false,
          },
        },
      ],
    },
    { signal: requests.signal }
  );
  agentId = agent.id;
  const stream = await client.beta.agents.sessions.create(
    {
      agent_id: agent.id,
      environment: { type: "none" },
      stream: true,
      input:
        `I am meeting with Pied Piper (example.com) about our customer-support software at ${meetingAt.toISOString()}. ` +
        "Get me up to speed on their business, recent product announcements, and questions I should ask. " +
        `Send me a concise briefing by ${briefingBy.toISOString()} so I have time to read it before the meeting.`,
    },
    { signal: requests.signal }
  );
  turnActive = true;
  for await (const event of stream) {
    if (event.type === "agent.session.created") {
      sessionId = event.session.id;
    }
    if (event.type === "agent.session.turn.item.done") {
      const call = event.item;
      if (
        call.type === "function_call" &&
        call.name === "request_user_input_async"
      ) {
        const key = `${call.turn_id}:${call.call_id}`;
        if (!seenCalls.has(key)) {
          seenCalls.add(key);
          // Start collecting the reply without blocking the event stream.
          const task = collectReply(event.session_id, call).catch(
            (error: unknown) => {
              replyError = error;
              requests.abort();
            }
          );
          replyTasks.add(task);
        }
      }
    }
    if (
      event.type === "agent.session.turn.item.done" &&
      event.item.type === "message" &&
      event.item.role === "assistant" &&
      event.item.phase === "final_answer" &&
      event.item.status === "completed"
    ) {
      finalAnswer = event.item.content.map((part) => part.text).join("\n");
    }
    if (event.type === "agent.session.turn.completed") {
      turnActive = false;
      closeQuestions();
      finalAnswer = await retrieveAnswer(event.session_id, event.turn.id);
      deliver(finalAnswer);
      break;
    }
    if (
      event.type === "agent.session.turn.failed" ||
      event.type === "agent.session.turn.cancelled" ||
      event.type === "agent.session.failed" ||
      event.type === "agent.session.environment.failed" ||
      event.type === "error"
    ) {
      throw new Error(`Agent lifecycle failure: ${event.type}`);
    }
  }
  if (replyError) throw replyError;
  if (!delivered && !deadlineReached) {
    throw new Error("The stream closed before the turn completed");
  }
} catch (error) {
  if (!deadlineReached) throw replyError || error;
} finally {
  clearTimeout(deliveryTimer);
  const mustCancel = turnActive || deadlineReached;
  turnActive = false;
  closeQuestions();
  requests.abort();
  await Promise.allSettled(replyTasks);
  try {
    if (sessionId) {
      try {
        if (mustCancel) {
          await client.beta.agents.sessions.events.create(sessionId, {
            events: [{ type: "agent.session.input.cancel" }],
          });
        }
      } finally {
        // Cancellation can briefly leave the session busy.
        await client.beta.agents.sessions.delete(sessionId, {
          maxRetries: 5,
          timeout: 10_000,
        });
      }
    }
  } finally {
    if (agentId) await client.beta.agents.delete(agentId);
  }
}
```

```
package main

import (
	"bufio"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"strings"
	"time"

	"github.com/openai/openai-go/v3"
	"github.com/openai/openai-go/v3/option"
)

func createAgent(ctx context.Context, client *openai.Client) (*openai.Agent, error) {
	return client.Beta.Agents.New(ctx, openai.BetaAgentNewParams{
		Name:  openai.String("Personal assistant"),
		Model: "gpt-6.3-astra",
		Instructions: openai.String("You are a personal assistant. Deliver useful, well-sourced answers within the user's time constraints. " +
			"Ask for clarification when it would materially improve the result, and keep making progress while a reply is pending. " +
			"State important uncertainties."),
		Experimental: openai.BetaAgentNewParamsExperimental{TimeAwareness: openai.Bool(true)},
		Tools: []openai.PersistedAgentToolParamUnion{
			{OfParamWebSearch: &openai.PersistedAgentToolParamWebSearch{Mode: "live"}},
			{OfParamFunction: &openai.PersistedAgentToolParamFunction{
				Name:        "request_user_input_async",
				Description: "Ask for missing context while continuing independent work.",
				Async:       openai.Bool(true),
				Parameters: map[string]any{
					"type": "object",
					"properties": map[string]any{
						"question": map[string]any{"type": "string"},
						"choices":  map[string]any{"type": "array", "items": map[string]any{"type": "string"}},
					},
					"required": []string{"question"}, "additionalProperties": false,
				},
			}},
		},
	})
}


func returnResult(ctx context.Context, client *openai.Client, sessionID string, call openai.AgentFunctionCallItem, answer string) error {
	result := map[string]string{"status": "no_answer"}
	if answer != "" {
		result = map[string]string{"status": "answered", "answer": answer}
	}
	output, err := json.Marshal(result)
	if err != nil {
		return err
	}
	return client.Beta.Agents.Sessions.Events.New(ctx, sessionID, openai.BetaAgentSessionEventNewParams{
		Events: []openai.AgentSessionInputParamUnion{{
			OfParamAgentSessionInputToolResult: &openai.AgentSessionInputParamAgentSessionInputToolResult{
				TurnID: call.TurnID, CallID: call.CallID, Success: true,
				Output: openai.AgentFunctionCallOutputParamUnion{OfString: openai.String(string(output))},
			},
		}},
	})
}


func retrieveAnswer(ctx context.Context, client *openai.Client, sessionID, turnID string) (string, error) {
	items := client.Beta.Agents.Sessions.Turns.Items.ListAutoPaging(ctx, sessionID, turnID,
		openai.BetaAgentSessionTurnItemListParams{Order: "desc"})
	for items.Next() {
		item := items.Current()
		if item.Type == "message" && item.Role == "assistant" && item.Status == "completed" && item.Phase == "final_answer" {
			var parts []string
			for _, part := range item.AsMessage().Content {
				if part.Type == "output_text" {
					parts = append(parts, part.Text)
				}
			}
			return strings.Join(parts, "\n"), nil
		}
	}
	return "", items.Err()
}


func consoleReplies(ctx context.Context) <-chan string {
	lines := make(chan string)
	go func() {
		defer close(lines)
		scanner := bufio.NewScanner(os.Stdin)
		for scanner.Scan() {
			select {
			case lines <- strings.TrimSpace(scanner.Text()):
			case <-ctx.Done():
				return
			}
		}
	}()
	return lines
}

type question struct {
	call  openai.AgentFunctionCallItem
	shown bool
}

func (q *question) show() error {
	args, _ := q.call.Arguments.(map[string]any)
	text, _ := args["question"].(string)
	if text == "" {
		return errors.New("the clarification tool did not supply a question")
	}
	fmt.Fprintln(os.Stderr, text)
	choices, _ := args["choices"].([]any)
	for _, choice := range choices {
		fmt.Fprintln(os.Stderr, " ", choice)
	}
	q.shown = true
	return nil
}

func run() (err error) {
	started := time.Now()
	replyCutoff := started.Add(10 * time.Minute)
	briefingBy := started.Add(12 * time.Minute)
	meetingAt := started.Add(15 * time.Minute)
	ctx, cancel := context.WithDeadline(context.Background(), briefingBy)
	defer cancel()
	client := openai.NewClient(option.WithMaxRetries(0))
	var agentID, sessionID, finalText string
	var active, delivered bool
	defer func() {
		if !delivered && errors.Is(ctx.Err(), context.DeadlineExceeded) {
			if finalText == "" {
				finalText = "No verified findings were available by the deadline."
			}
			fmt.Println(finalText)
			err = nil
		}
		cleanup, finish := context.WithTimeout(context.Background(), time.Minute)
		defer finish()
		if sessionID != "" {
			if active {
				err = errors.Join(err, client.Beta.Agents.Sessions.Events.New(cleanup, sessionID, openai.BetaAgentSessionEventNewParams{
					Events: []openai.AgentSessionInputParamUnion{{OfParamAgentSessionInputCancel: &openai.AgentSessionInputParamAgentSessionInputCancel{}}},
				}))
			}
			// A cancelled turn can take a moment to release its session.
			_, deleteErr := client.Beta.Agents.Sessions.Delete(cleanup, sessionID, option.WithMaxRetries(4))
			err = errors.Join(err, deleteErr)
		}
		if agentID != "" {
			_, deleteErr := client.Beta.Agents.Delete(cleanup, agentID)
			err = errors.Join(err, deleteErr)
		}
	}()

	agent, err := createAgent(ctx, &client)
	if err != nil {
		return err
	}
	agentID = agent.ID
	streamCtx, stopStream := context.WithCancel(ctx)
	events := client.Beta.Agents.Sessions.NewStreaming(streamCtx, openai.BetaAgentSessionNewParams{
		AgentID:     openai.String(agent.ID),
		Environment: openai.EnvironmentParamUnion{OfParamNone: &openai.EnvironmentParamNone{}},
		Input: openai.BetaAgentSessionNewParamsInputUnion{OfString: openai.String(fmt.Sprintf(
			"I am meeting with Pied Piper (example.com) about our customer-support software at %s. "+
				"Get me up to speed on their business, recent product announcements, and questions I should ask. "+
				"Send me a concise briefing by %s so I have time to read it before the meeting.",
			meetingAt.UTC().Format(time.RFC3339), briefingBy.UTC().Format(time.RFC3339)))},
	})
	incoming := make(chan openai.AgentSessionEventUnion)
	readerDone := make(chan struct{})
	go func() {
		defer close(readerDone)
		defer close(incoming)
		defer events.Close()
		for events.Next() {
			select {
			case incoming <- events.Current():
			case <-streamCtx.Done():
				return
			}
		}
	}()
	defer func() {
		stopStream()
		<-readerDone
	}()

	lines := consoleReplies(ctx)
	cutoffTimer := time.NewTimer(time.Until(replyCutoff))
	defer cutoffTimer.Stop()
	seen := map[string]bool{}
	var pending []question
	for {
		var reply <-chan string
		if len(pending) != 0 {
			if !time.Now().Before(replyCutoff) || lines == nil {
				if err := returnResult(ctx, &client, sessionID, pending[0].call, ""); err != nil {
					return err
				}
				pending = pending[1:]
				continue
			}
			if !pending[0].shown {
				if err := pending[0].show(); err != nil {
					return err
				}
			}
			reply = lines
		}
		select {
		case <-ctx.Done():
			return ctx.Err()
		case <-cutoffTimer.C:
			continue
		case answer, open := <-reply:
			if !open {
				lines = nil
			}
			if !time.Now().Before(replyCutoff) {
				answer = ""
			}
			if err := returnResult(ctx, &client, sessionID, pending[0].call, answer); err != nil {
				return err
			}
			pending = pending[1:]
		case event, open := <-incoming:
			if !open {
				if err := events.Err(); err != nil {
					return err
				}
				return errors.New("the session stream closed before the turn finished")
			}
			switch event.Type {
			case "agent.session.created":
				sessionID, active = event.Session.ID, true
			case "agent.session.turn.item.done":
				item := event.AsAgentSessionTurnItemDone().Item
				if item.Type == "function_call" && item.Name == "request_user_input_async" {
					call := item.AsFunctionCall()
					key := call.TurnID + "/" + call.CallID
					if !seen[key] {
						seen[key] = true
						pending = append(pending, question{call: call})
					}
				}
				if item.Type == "message" && item.Status == "completed" && item.Phase == "final_answer" {
					var parts []string
					for _, part := range item.AsMessage().Content {
						parts = append(parts, part.Text)
					}
					finalText = strings.Join(parts, "\n")
				}
			case "agent.session.turn.completed":
				active = false
				answer, err := retrieveAnswer(ctx, &client, sessionID, event.Turn.ID)
				if err != nil {
					return err
				}
				if answer == "" {
					answer = finalText
				}
				if answer == "" {
					return errors.New("the completed turn has no final briefing")
				}
				fmt.Println(answer)
				delivered = true
				return nil
			case "agent.session.turn.failed", "agent.session.turn.cancelled", "agent.session.failed", "agent.session.environment.failed", "error":
				return fmt.Errorf("meeting briefing stopped: %s", event.Type)
			}
		}
	}
}

func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
```

```
import com.fasterxml.jackson.databind.json.JsonMapper;
import com.openai.client.OpenAIClient;
import com.openai.client.okhttp.OpenAIOkHttpClient;
import com.openai.core.JsonValue;
import com.openai.core.RequestOptions;
import com.openai.core.http.StreamResponse;
import com.openai.models.beta.agents.AgentCreateParams;
import com.openai.models.beta.agents.AgentFunctionCallItem;
import com.openai.models.beta.agents.AgentSessionEvent;
import com.openai.models.beta.agents.AgentSessionInputParam;
import com.openai.models.beta.agents.PersistedAgentToolParam;
import com.openai.models.beta.agents.sessions.SessionCreateParams;
import com.openai.models.beta.agents.sessions.events.EventCreateParams;
import com.openai.models.beta.agents.sessions.turns.items.ItemListParams;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.time.Duration;
import java.time.Instant;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.Executors;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicReference;
import java.util.stream.Collectors;

public final class MeetingPreparation {
  public record Question(String question, List<String> choices) {}

  private final OpenAIClient client =
      OpenAIOkHttpClient.builder().fromEnv().timeout(Duration.ofSeconds(30)).maxRetries(0).build();
  private final Instant startedAt = Instant.now();
  private final Instant meetingAt = startedAt.plus(Duration.ofMinutes(15));
  private final Instant briefingBy = startedAt.plus(Duration.ofMinutes(12));
  private final Instant replyCutoff = startedAt.plus(Duration.ofMinutes(10));
  private final BlockingQueue<String> replies = new LinkedBlockingQueue<>();
  private final Set<String> seenCalls = new HashSet<>();
  private final AtomicBoolean active = new AtomicBoolean();
  private final AtomicBoolean expired = new AtomicBoolean();
  private final AtomicBoolean delivered = new AtomicBoolean();
  private final AtomicReference<StreamResponse<AgentSessionEvent>> streamRef =
      new AtomicReference<>();
  private final AtomicReference<RuntimeException> replyError = new AtomicReference<>();
  private final java.util.concurrent.ExecutorService replyWorker =
      Executors.newSingleThreadExecutor();
  private final java.util.concurrent.ScheduledExecutorService timers =
      Executors.newSingleThreadScheduledExecutor();
  private String agentId;
  private String sessionId;
  private volatile String finalAnswer = "";

  public static void main(String[] args) throws Exception {
    new MeetingPreparation().run();
  }

  private void run() throws Exception {
    startInputReader();
    var deliveryTimer =
        timers.schedule(
            () -> {
              expired.set(true);
              deliver(
                  finalAnswer.isBlank()
                      ? "No results were verified by the briefing deadline."
                      : finalAnswer);
              active.set(false);
              closeStream();
            },
            Math.max(0, Duration.between(Instant.now(), briefingBy).toMillis()),
            TimeUnit.MILLISECONDS);
    try {
      var agent =
          client
              .beta()
              .agents()
              .create(
                  AgentCreateParams.builder()
                      .name("Personal assistant")
                      .model("gpt-6.3-astra")
                      .instructions(
                          "You are a personal assistant. Deliver useful, well-sourced answers"
                              + " within the user's time constraints. Ask for clarification when it"
                              + " would materially improve the result, and keep making progress"
                              + " while a reply is pending. State important uncertainties.")
                      .experimental(
                          AgentCreateParams.Experimental.builder().timeAwareness(true).build())
                      .addTool(
                          PersistedAgentToolParam.WebSearch.builder()
                              .mode(PersistedAgentToolParam.WebSearch.Mode.LIVE)
                              .build())
                      .addTool(
                          PersistedAgentToolParam.Function.builder()
                              .name("request_user_input_async")
                              .description(
                                  "Ask the user for context. The result contains their reply or"
                                      + " reports that the question expired.")
                              .async(true)
                              .parameters(
                                  PersistedAgentToolParam.Function.Parameters.builder()
                                      .putAdditionalProperty("type", JsonValue.from("object"))
                                      .putAdditionalProperty(
                                          "properties",
                                          JsonValue.from(
                                              Map.of(
                                                  "question", Map.of("type", "string"),
                                                  "choices",
                                                      Map.of(
                                                          "type",
                                                          "array",
                                                          "items",
                                                          Map.of("type", "string"),
                                                          "description",
                                                          "Optional suggested replies to"
                                                              + " display with the question."))))
                                      .putAdditionalProperty(
                                          "required", JsonValue.from(List.of("question")))
                                      .putAdditionalProperty(
                                          "additionalProperties", JsonValue.from(false))
                                      .build())
                              .build())
                      .build());
      agentId = agent.id();
      if (expired.get()) return;
      try (var events =
          client
              .beta()
              .agents()
              .sessions()
              .createStreaming(
                  SessionCreateParams.builder()
                      .agentId(agent.id())
                      .environmentNone()
                      .input(
                          "I am meeting with Pied Piper (example.com) about our customer-support software at "
                              + meetingAt
                              + ". Get me up to speed on their business, recent product"
                              + " announcements, and questions I should ask. Send me a concise"
                              + " briefing by "
                              + briefingBy
                              + " so I have time to read it before the meeting.")
                      .build(),
                  RequestOptions.builder()
                      .timeout(
                          Duration.ofMillis(
                              Math.max(
                                  1,
                                  Duration.between(Instant.now(), briefingBy).toMillis() + 1000)))
                      .build())) {
        streamRef.set(events);
        if (expired.get()) return;
        active.set(true);
        var iterator = events.stream().iterator();
        while (!expired.get() && iterator.hasNext()) {
          var event = iterator.next();
          event.created().ifPresent(created -> sessionId = created.session().id());
          if (event.turnItemDone().isPresent()) {
            var item = event.turnItemDone().get().item();
            if (item.functionCall().isPresent()) {
              var call = item.functionCall().get();
              String key = call.turnId() + ":" + call.callId();
              if (call.name().equals("request_user_input_async") && seenCalls.add(key)) {
                // Collect the reply on another thread while consuming session events.
                replyWorker.submit(
                    () -> collectReply(event.turnItemDone().get().sessionId(), call));
              }
            }
          }
          event
              .turnItemDone()
              .flatMap(done -> done.item().message())
              .filter(message -> message.status().toString().equals("completed"))
              .filter(
                  message ->
                      message
                          .phase()
                          .map(phase -> phase.toString().equals("final_answer"))
                          .orElse(false))
              .ifPresent(
                  message ->
                      finalAnswer =
                          message.content().stream()
                              .map(part -> part.text())
                              .collect(Collectors.joining("\n")));
          if (event.turnCompleted().isPresent()) {
            active.set(false);
            replyWorker.shutdownNow();
            var completed = event.turnCompleted().get();
            finalAnswer = retrieveAnswer(completed.sessionId(), completed.turn().id());
            deliver(finalAnswer);
            break;
          }
          if (event.turnFailed().isPresent()
              || event.turnCancelled().isPresent()
              || event.failed().isPresent()
              || event.environmentFailed().isPresent()
              || event.error().isPresent()) {
            throw new IllegalStateException("Agent lifecycle failure: " + event);
          }
        }
      }
      if (replyError.get() != null) throw replyError.get();
      if (!delivered.get())
        throw new IllegalStateException("Stream closed before the turn completed");
    } catch (RuntimeException error) {
      if (!expired.get()) throw error;
    } finally {
      deliveryTimer.cancel(false);
      boolean mustCancel = active.getAndSet(false) || expired.get();
      replyWorker.shutdownNow();
      timers.shutdownNow();
      closeStream();
      try {
        if (sessionId != null) {
          try {
            if (mustCancel) {
              client
                  .beta()
                  .agents()
                  .sessions()
                  .events()
                  .create(
                      EventCreateParams.builder()
                          .sessionId(sessionId)
                          .addEventAgentSessionInputCancel()
                          .build());
            }
          } finally {
            // Cancellation settles asynchronously; retry a temporary deletion conflict.
            client
                .withOptions(options -> options.maxRetries(5).timeout(Duration.ofSeconds(10)))
                .beta()
                .agents()
                .sessions()
                .delete(sessionId);
          }
        }
      } finally {
        if (agentId != null) client.beta().agents().delete(agentId);
      }
    }
  }

  private void collectReply(String sessionId, AgentFunctionCallItem call) {
    try {
      var question = call._arguments().convert(Question.class);
      System.err.println(question.question());
      if (question.choices() != null) System.err.println(String.join(" / ", question.choices()));
      long remaining = Math.max(0, Duration.between(Instant.now(), replyCutoff).toMillis());
      String answer = remaining == 0 ? null : replies.poll(remaining, TimeUnit.MILLISECONDS);
      if (Instant.now().isAfter(replyCutoff)) answer = null;
      if (active.get() && !expired.get()) returnResult(sessionId, call, answer);
    } catch (InterruptedException ignored) {
      Thread.currentThread().interrupt();
    } catch (Exception error) {
      if (active.get() && !expired.get()) {
        replyError.set(new IllegalStateException("Could not return the reply", error));
        closeStream();
      }
    }
  }

  private void returnResult(String sessionId, AgentFunctionCallItem call, String answer)
      throws Exception {
    var result =
        answer == null || answer.isBlank()
            ? Map.of("status", "no_answer")
            : Map.of("status", "answered", "answer", answer);
    client
        .beta()
        .agents()
        .sessions()
        .events()
        .create(
            EventCreateParams.builder()
                .sessionId(sessionId)
                .addEvent(
                    AgentSessionInputParam.AgentSessionInputToolResult.builder()
                        .turnId(call.turnId())
                        .callId(call.callId())
                        .success(true)
                        .output(new JsonMapper().writeValueAsString(result))
                        .build())
                .build());
  }


  private String retrieveAnswer(String sessionId, String turnId) {
    var items =
        client
            .beta()
            .agents()
            .sessions()
            .turns()
            .items()
            .list(
                ItemListParams.builder()
                    .sessionId(sessionId)
                    .turnId(turnId)
                    .order(ItemListParams.Order.DESC)
                    .build());
    for (var item : items.autoPager()) {
      if (item.message().isEmpty()) continue;
      var message = item.message().get();
      if (message.role().toString().equals("assistant")
          && message.status().toString().equals("completed")
          && message.phase().map(phase -> phase.toString().equals("final_answer")).orElse(false)) {
        return message.content().stream()
            .flatMap(part -> part.outputText().stream())
            .map(part -> part.text())
            .collect(Collectors.joining("\n"));
      }
    }
    throw new IllegalStateException("The completed turn has no final answer");
  }


  private void deliver(String text) {
    if (delivered.compareAndSet(false, true)) System.out.println(text);
  }

  private void closeStream() {
    var stream = streamRef.getAndSet(null);
    if (stream != null) stream.close();
  }

  private void startInputReader() {
    var input =
        new Thread(
            () -> {
              try {
                var reader = new BufferedReader(new InputStreamReader(System.in));
                String line;
                while ((line = reader.readLine()) != null) replies.add(line.trim());
              } catch (java.io.IOException error) {
                System.err.println("Input closed: " + error.getMessage());
              }
            });
    input.setDaemon(true);
    input.start();
  }
}
```

```
require "openai"
require "json"
require "time"
require "timeout"

def create_agent(client)
  client.beta.agents.create(
    name: "Personal assistant",
    model: "gpt-6.3-astra",
    experimental: { time_awareness: true },
    instructions: "You are a personal assistant. Deliver useful, well-sourced answers " \
      "within the user's time constraints. Ask for clarification when it would " \
      "materially improve the result, and keep making progress while a reply is " \
      "pending. State important uncertainties.",
    tools: [
      {
        type: "web_search",
        mode: "live"
      },
      {
        type: "function",
        name: "request_user_input_async",
        description: "Ask for missing context while continuing independent work.",
        async: true,
        parameters: {
          type: "object",
          properties: {
            question: { type: "string" },
            choices: {
              type: "array",
              items: { type: "string" }
            }
          },
          required: ["question"],
          additionalProperties: false
        }
      }
    ]
  )
end

def monotonic_time
  Process.clock_gettime(Process::CLOCK_MONOTONIC)
end

def console_reply(arguments, input_lock, cutoff)
  remaining = cutoff - monotonic_time
  return if remaining <= 0

  Timeout.timeout(remaining) do
    input_lock.synchronize do
      return if monotonic_time >= cutoff

      question = arguments.transform_keys(&:to_s)
      warn question.fetch("question")
      Array(question["choices"]).each { |choice| warn "  #{choice}" }
      line = $stdin.gets
      sleep([cutoff - monotonic_time, 0].max) if line.nil?
      line&.strip if monotonic_time < cutoff
    end
  end
rescue Timeout::Error
  nil
end

def return_result(sessions, session_id, call, answer)
  result = if answer.nil? || answer.empty?
             { status: "no_answer" }
           else
             {
               status: "answered",
               answer: answer
             }
           end
  sessions.events.create(
    session_id,
    events: [
      {
        type: "agent.session.input.tool_result",
        turn_id: call.turn_id,
        call_id: call.call_id,
        success: true,
        output: JSON.generate(result)
      }
    ]
  )
end

def final_text(item)
  return unless item.type.to_s == "message" && item.role.to_s == "assistant" &&
                item.status.to_s == "completed" && item.phase.to_s == "final_answer"

  text = item.content.select { |part| part.type.to_s == "output_text" }.map(&:text).join("\n")
  text unless text.empty?
end

def retrieve_answer(sessions, session_id, turn_id)
  page = sessions.turns.items.list(turn_id, session_id: session_id, order: "desc")
  page.auto_paging_each do |item|
    text = final_text(item)
    return text if text && !text.empty?
  end
  nil
end

def prepare_briefing(client, agent_id)
  sessions = client.beta.agents.sessions
  state = {
    session_id: nil,
    stream: nil,
    status: nil,
    answer: nil
  }
  questions = {}
  input_lock = Mutex.new
  cutoff = monotonic_time + 10 * 60

  begin
    Timeout.timeout(12 * 60) do
      now = Time.now.utc
      meeting = (now + 15 * 60).iso8601
      delivery = (now + 12 * 60).iso8601
      stream = sessions.create_streaming(
        agent_id: agent_id,
        environment: { type: "none" },
        input: "I am meeting with Pied Piper (example.com) about our customer-support software " \
          "at #{meeting}. Get me up to speed on their business, recent product " \
          "announcements, and questions I should ask. Send me a concise briefing " \
          "by #{delivery} so I have time to read it before the meeting."
      )
      state[:stream] = stream
      stream.each do |event|
        questions.each_value { |thread| thread.value unless thread.alive? }
        case event
        when OpenAI::Models::Beta::AgentSessionCreatedEvent
          state[:session_id] = event.session.id
          state[:status] = :active
        when OpenAI::Models::Beta::AgentSessionTurnItemDoneEvent
          item = event.item
          if item.is_a?(OpenAI::Models::Beta::AgentFunctionCallItem) &&
             item.name == "request_user_input_async" && !questions.key?(item.call_id)
            questions[item.call_id] = Thread.new(item, event.session_id) do |call, id|
              answer = console_reply(call.arguments, input_lock, cutoff)
              return_result(sessions, id, call, answer)
            rescue OpenAI::Errors::ConflictError
              # The turn can finish while the reply is in flight.
              nil
            end
          end
          state[:answer] = final_text(item) || state[:answer]
        when OpenAI::Models::Beta::AgentSessionTurnCompletedEvent
          state[:status] = :completed
          questions.each_value(&:kill)
          state[:answer] = retrieve_answer(sessions, event.session_id, event.turn.id) || state[:answer]
          break
        when OpenAI::Models::Beta::AgentSessionTurnFailedEvent,
            OpenAI::Models::Beta::AgentSessionTurnCancelledEvent,
            OpenAI::Models::Beta::AgentSessionFailedEvent,
            OpenAI::Models::Beta::AgentSessionEnvironmentFailedEvent
          state[:status] = :failed
          raise "Meeting briefing stopped: #{event.type}"
        when OpenAI::Models::Beta::AgentSessionErrorEvent
          raise "Meeting briefing stopped: #{event.type}"
        end
      end
      raise "The event stream closed before the turn completed." unless state[:status] == :completed
    end
    puts(state[:answer] || "No verified findings were available.")
  rescue Timeout::Error
    puts(state[:answer] || "No verified findings were available by the deadline.")
  ensure
    $stdout.flush
    questions.each_value(&:kill)
    begin
      state[:stream]&.close
      session_id = state[:session_id]
      sessions.events.create(session_id, events: [{ type: "agent.session.input.cancel" }]) if state[:status] == :active && session_id
    ensure
      if state[:session_id]
        # Cancellation settles asynchronously; retry a temporary deletion conflict.
        sessions.delete(
          state[:session_id],
          request_options: {
            max_retries: 5,
            timeout: 10
          }
        )
      end
    end
  end
end

client = OpenAI::Client.new(max_retries: 0, timeout: 12 * 60)
agent = create_agent(client)
begin
  prepare_briefing(client, agent.id)
ensure
  client.beta.agents.delete(agent.id)
end
```

## Responses API 循环中的时间感知

如果你的个人智能体使用手写的 [Responses API 循环](https://developers.openai.com/api/docs/guides/function-calling)，应用就需要让模型持续了解距简报交付还有多少时间。计算一次截止时间，然后在每次模型请求之前——包括提交工具结果的请求——都追加一条新的时间提醒。

下面的步骤实现同一个会议准备任务。每个 Responses 请求都包含为模型更新过的时间提醒。一个应用级计时器贯穿整个循环运行，因此即使某个请求或工具耗时过长，交付仍然会进行。

告诉智能体要调研的公司和简报的交付时间。保持相同的通用指令和[异步提问工具](https://developers.openai.com/api/docs/guides/async-tool-calling#add-a-tool-to-ask-the-user-for-input)，由模型自己决定是否需要澄清。

会议 15 分钟后开始，简报 12 分钟后交付，应用在任务开始 10 分钟后关闭未回答的问题。在整个任务过程中保持这些时间点不变。

```
import asyncio
import json
import os
import sys
from contextlib import suppress
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from threading import Thread

from openai import APITimeoutError, AsyncOpenAI, OpenAIError
from openai.types.responses import (
    Response,
    ResponseFunctionToolCall,
    ResponseInputItemParam,
    ToolParam,
)

instructions = (
    "You are a personal assistant. Deliver useful, well-sourced answers "
    "within the user's time constraints. Ask for clarification when it "
    "would materially improve the result, and keep making progress while "
    "a reply is pending. State important uncertainties."
)
tools: list[ToolParam] = [
    {"type": "web_search"},
    {
        "type": "function",
        "name": "request_user_input_async",
        "description": "Ask for missing context while continuing independent work.",
        "async": True,
        "strict": False,
        "parameters": {
            "type": "object",
            "properties": {
                "question": {"type": "string"},
                "choices": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["question"],
            "additionalProperties": False,
        },
    },
]

@dataclass
class State:
    response_ids: list[str] = field(default_factory=list)
    questions: dict[str, asyncio.Task[ResponseInputItemParam]] = field(
        default_factory=dict
    )
    seen_calls: set[str] = field(default_factory=set)
    latest_response_id: str | None = None
    saved_answer: str = ""

def configure_task():
    now = datetime.now(UTC)
    started = asyncio.get_running_loop().time()
    meeting = (now + timedelta(minutes=15)).isoformat(timespec="seconds")
    delivery = (now + timedelta(minutes=12)).isoformat(timespec="seconds")
    reply_cutoff = started + 10 * 60
    delivery_cutoff = started + 12 * 60
    input_items = [
        {
            "role": "user",
            "content": (
                f"I am meeting with Pied Piper (example.com) about our customer-support software at "
                f"{meeting}. Get me up to speed on their business, recent product "
                f"announcements, and questions I should ask. Send me a concise briefing by "
                f"{delivery} so I have time to read it before the meeting."
            ),
        }
    ]
    return input_items, reply_cutoff, delivery_cutoff
```

```
import OpenAI from "openai";
import { createInterface } from "node:readline";

const requests = new AbortController();

const instructions =
  "You are a personal assistant. Deliver useful, well-sourced answers within the user's time constraints. " +
  "Ask for clarification when it would materially improve the result, and keep making progress while a reply is pending. " +
  "Async tool results arrive in a later response. After completing independent work, end the current response so the application can return pending results. " +
  "State important uncertainties.";

const tools: OpenAI.Responses.Tool[] = [
  { type: "web_search" },
  {
    type: "function",
    name: "request_user_input_async",
    description:
      "Ask the user for context. The result contains their reply or reports that the question expired.",
    async: true,
    strict: false,
    parameters: {
      type: "object",
      properties: {
        question: { type: "string" },
        choices: {
          type: "array",
          items: { type: "string" },
          description:
            "Optional suggested replies to display with the question.",
        },
      },
      required: ["question"],
      additionalProperties: false,
    },
  },
];

const startedAt = Date.now();
const monotonicStart = performance.now();
const meetingAt = new Date(startedAt + 15 * 60_000);
const briefingBy = new Date(startedAt + 12 * 60_000);
const deliveryLimit = monotonicStart + 12 * 60_000;
const replyLimit = monotonicStart + 10 * 60_000;
const initialInput: OpenAI.Responses.ResponseInput = [
  {
    role: "user",
    content:
      `I am meeting with Pied Piper (example.com) about our customer-support software at ${meetingAt.toISOString()}. ` +
      "Get me up to speed on their business, recent product announcements, and questions I should ask. " +
      `Send me a concise briefing by ${briefingBy.toISOString()} so I have time to read it before the meeting.`,
  },
];

const responseIds = new Set<string>();
let latestResponseId: string | undefined;
let finalAnswer = "";
let delivered = false;
let deadlineReached = false;
let closed = false;
let replyError: unknown;
```

```
package main

import (
	"bufio"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"strings"
	"sync"
	"time"

	"github.com/openai/openai-go/v3"
	"github.com/openai/openai-go/v3/option"
	"github.com/openai/openai-go/v3/packages/ssestream"
	"github.com/openai/openai-go/v3/responses"
)

const instructions = "You are a personal assistant. Deliver useful, well-sourced answers " +
	"within the user's time constraints. Ask for clarification when it would " +
	"materially improve the result, and keep making progress while a reply is " +
	"pending. State important uncertainties."

func meetingTools() []responses.ToolUnionParam {
	question := responses.ToolParamOfFunction("request_user_input_async", map[string]any{
		"type": "object",
		"properties": map[string]any{
			"question": map[string]string{"type": "string"},
			"choices":  map[string]any{"type": "array", "items": map[string]string{"type": "string"}},
		},
		"required":             []string{"question"},
		"additionalProperties": false,
	}, false)
	question.OfFunction.Async = openai.Bool(true)
	question.OfFunction.Description = openai.String("Ask for missing context while continuing independent work.")
	return []responses.ToolUnionParam{responses.ToolParamOfWebSearch("web_search"), question}
}

func deadlines(now time.Time) (meeting, delivery, replyCutoff time.Time) {
	return now.Add(15 * time.Minute), now.Add(12 * time.Minute), now.Add(10 * time.Minute)
}

func userRequest(meeting, delivery time.Time) responses.ResponseInputParam {
	text := fmt.Sprintf("I am meeting with Pied Piper (example.com) about our customer-support software at %s. "+
		"Get me up to speed on their business, recent product announcements, and questions I should ask. "+
		"Send me a concise briefing by %s so I have time to read it before the meeting.",
		meeting.UTC().Format(time.RFC3339), delivery.UTC().Format(time.RFC3339))
	return responses.ResponseInputParam{responses.ResponseInputItemParamOfMessage(text, "user")}
}
```

```
import com.fasterxml.jackson.databind.json.JsonMapper;
import com.openai.client.OpenAIClient;
import com.openai.client.okhttp.OpenAIOkHttpClient;
import com.openai.core.JsonValue;
import com.openai.core.RequestOptions;
import com.openai.core.http.AsyncStreamResponse;
import com.openai.models.responses.EasyInputMessage;
import com.openai.models.responses.FunctionTool;
import com.openai.models.responses.ResponseCreateParams;
import com.openai.models.responses.ResponseFunctionToolCall;
import com.openai.models.responses.ResponseInputItem;
import com.openai.models.responses.ResponseStreamEvent;
import com.openai.models.responses.Tool;
import com.openai.models.responses.WebSearchTool;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicReference;
import java.util.stream.Collectors;

private final String instructions =
    "You are a personal assistant. Deliver useful, well-sourced answers within the user's time"
        + " constraints. Ask for clarification when it would materially improve the result, and"
        + " keep making progress while a reply is pending. State important uncertainties.";
private final List<Tool> tools =
    List.of(
        Tool.ofWebSearch(WebSearchTool.builder().type(WebSearchTool.Type.WEB_SEARCH).build()),
        Tool.ofFunction(
            FunctionTool.builder()
                .name("request_user_input_async")
                .description(
                    "Ask the user for context. The result contains their reply or reports that the question expired.")
                .async(true)
                .strict(false)
                .parameters(
                    FunctionTool.Parameters.builder()
                        .putAdditionalProperty("type", JsonValue.from("object"))
                        .putAdditionalProperty(
                            "properties",
                            JsonValue.from(
                                Map.of(
                                    "question", Map.of("type", "string"),
                                    "choices",
                                        Map.of(
                                            "type",
                                            "array",
                                            "items",
                                            Map.of("type", "string"),
                                            "description",
                                            "Optional suggested replies to display with the question."))))
                        .putAdditionalProperty("required", JsonValue.from(List.of("question")))
                        .putAdditionalProperty("additionalProperties", JsonValue.from(false))
                        .build())
                .build()));
private final Instant startedAt = Instant.now();
private final long monotonicStart = System.nanoTime();
private final Instant meetingAt = startedAt.plus(Duration.ofMinutes(15));
private final Instant briefingBy = startedAt.plus(Duration.ofMinutes(12));
private final long deliveryLimit = monotonicStart + Duration.ofMinutes(12).toNanos();
private final long replyLimit = monotonicStart + Duration.ofMinutes(10).toNanos();
private final List<ResponseInputItem> initialInput =
    List.of(
        ResponseInputItem.ofEasyInputMessage(
            EasyInputMessage.builder()
                .role(EasyInputMessage.Role.USER)
                .content(
                    "I am meeting with Pied Piper (example.com) about our customer-support software at "
                        + meetingAt
                        + ". Get me up to speed on their business, recent product announcements,"
                        + " and questions I should ask. Send me a concise briefing by "
                        + briefingBy
                        + " so I have time to read it before the meeting.")
                .build()));
private final Set<String> responseIds = ConcurrentHashMap.newKeySet();
private final AtomicReference<AsyncStreamResponse<ResponseStreamEvent>> streamRef =
    new AtomicReference<>();
private final AtomicBoolean expired = new AtomicBoolean();
private final AtomicBoolean delivered = new AtomicBoolean();
private final AtomicBoolean closed = new AtomicBoolean();
private final AtomicReference<RuntimeException> replyError = new AtomicReference<>();
private volatile String latestResponseId;
private volatile String finalAnswer = "";
```

```
require "json"
require "openai"
require "time"
require "timeout"

INSTRUCTIONS = "You are a personal assistant. Deliver useful, well-sourced answers " \
  "within the user's time constraints. Ask for clarification when it would " \
  "materially improve the result, and keep making progress while a reply is " \
  "pending. State important uncertainties."
TOOLS = [
  { type: "web_search" },
  {
    type: "function",
    name: "request_user_input_async",
    description: "Ask for missing context while continuing independent work.",
    async: true,
    strict: false,
    parameters: {
      type: "object",
      properties: {
        question: { type: "string" },
        choices: {
          type: "array",
          items: { type: "string" }
        }
      },
      required: ["question"],
      additionalProperties: false
    }
  }
].freeze

def deadlines(now)
  {
    meeting: now + 15 * 60,
    delivery: now + 12 * 60,
    reply: now + 10 * 60
  }
end

def user_request(meeting, delivery)
  {
    role: "user",
    content: "I am meeting with Pied Piper (example.com) about our customer-support software at " \
      "#{meeting.utc.iso8601}. Get me up to speed on their business, recent product " \
      "announcements, and questions I should ask. Send me a concise briefing by " \
      "#{delivery.utc.iso8601} so I have time to read it before the meeting."
  }
end
```

```
work=$(mktemp -d)
stream_pid=""
timer_pid=""
reader_pid=""
owned='[]'
latest_response_id=""
pending='{}'
seen='{}'
ready='[]'
exec 4<&0
started=$(date +%s)
reply_cutoff=$((SECONDS + 10 * 60))
delivery_cutoff=$((SECONDS + 12 * 60))
meeting=$(jq -nr --argjson start "$started" '$start + 900 | strftime("%Y-%m-%dT%H:%M:%SZ")')
delivery=$(jq -nr --argjson start "$started" '$start + 720 | strftime("%Y-%m-%dT%H:%M:%SZ")')
input=$(jq -nc --arg meeting "$meeting" --arg delivery "$delivery" '[{
  role: "user",
  content: ("I am meeting with Pied Piper (example.com) about our customer-support software at " +
    $meeting + ". Get me up to speed on their business, recent product announcements, " +
    "and questions I should ask. Send me a concise briefing by " + $delivery +
    " so I have time to read it before the meeting.")
}]')
configuration=$(cat <<'JSON'
{
  "model": "gpt-6.3-astra",
  "instructions": "You are a personal assistant. Deliver useful, well-sourced answers within the user's time constraints. Ask for clarification when it would materially improve the result, and keep making progress while a reply is pending. State important uncertainties.",
  "tools": [
    {"type": "web_search"},
    {
      "type": "function",
      "name": "request_user_input_async",
      "description": "Ask for missing context while continuing independent work.",
      "async": true,
      "strict": false,
      "parameters": {
        "type": "object",
        "properties": {
          "question": {"type": "string"},
          "choices": {"type": "array", "items": {"type": "string"}}
        },
        "required": ["question"],
        "additionalProperties": false
      }
    }
  ],
  "store": true,
  "stream": true
}
JSON
)
```

模型在决定下一步做什么时需要重新读取时钟。为初始请求和每一次续接使用同一个请求辅助函数，让时钟更新集中在一处。

在调用 [Responses API](https://developers.openai.com/api/reference/resources/responses/methods/create) 之前，把当前 UTC 时间作为 [developer 消息](https://developers.openai.com/api/docs/guides/text#message-roles-and-instruction-following)追加到用户输入或工具结果之后。每次请求都发送 instructions 和 tools。最初的截止时间则保留在对话历史中。

```
async def start_response(input_items, previous_response_id, delivery_cutoff):
    remaining = delivery_cutoff - asyncio.get_running_loop().time()
    if remaining <= 0:
        raise TimeoutError
    current_time = datetime.now(UTC).isoformat(timespec="seconds")
    return await client.responses.create(
        model="gpt-6.3-astra",
        instructions=instructions,
        tools=tools,
        previous_response_id=previous_response_id,
        input=[
            *input_items,
            {"role": "developer", "content": f"Current time: {current_time}."},
        ],
        store=True,
        stream=True,
        timeout=remaining,
    )
```

```
function request(input: OpenAI.Responses.ResponseInput) {
  return client.responses.create(
    {
      model: "gpt-6.3-astra",
      instructions,
      tools,
      store: true,
      previous_response_id: latestResponseId,
      input: [
        ...input,
        {
          role: "developer",
          content: `Current time: ${new Date().toISOString()}.`,
        },
      ],
      stream: true,
    },
    {
      signal: requests.signal,
      timeout: Math.max(1, Math.ceil(deliveryLimit - performance.now()) + 1000),
    }
  );
}
```

```
func startResponse(ctx context.Context, client *openai.Client, input responses.ResponseInputParam, previousID string) *ssestream.Stream[responses.ResponseStreamEventUnion] {
	clock := responses.ResponseInputItemParamOfMessage(
		"Current time: "+time.Now().UTC().Format(time.RFC3339)+".", "developer")
	params := responses.ResponseNewParams{
		Model:        "gpt-6.3-astra",
		Tools:        meetingTools(),
		Instructions: openai.String(instructions),
		Store:        openai.Bool(true),
		Input:        responses.ResponseNewParamsInputUnion{OfInputItemList: append(input, clock)},
	}
	if previousID != "" {
		params.PreviousResponseID = openai.String(previousID)
	}
	return client.Responses.NewStreaming(ctx, params)
}
```

```
private AsyncStreamResponse<ResponseStreamEvent> request(List<ResponseInputItem> input) {
  var params =
      ResponseCreateParams.builder()
          .model("gpt-6.3-astra")
          .instructions(instructions)
          .tools(tools)
          .store(true)
          .previousResponseId(Optional.ofNullable(latestResponseId));
  var options =
      RequestOptions.builder()
          .timeout(
              Duration.ofNanos(Math.max(1, deliveryLimit - System.nanoTime())).plusSeconds(1))
          .build();
  var requestInput = new ArrayList<>(input);
  requestInput.add(
      ResponseInputItem.ofEasyInputMessage(
          EasyInputMessage.builder()
              .role(EasyInputMessage.Role.DEVELOPER)
              .content("Current time: " + Instant.now() + ".")
              .build()));
  return client
      .async()
      .responses()
      .createStreaming(params.inputOfResponse(requestInput).build(), options);
}
```

```
def start_response(client, input, previous_id)
  reminder = {
    role: "developer",
    content: "Current time: #{Time.now.utc.iso8601}."
  }
  params = {
    model: "gpt-6.3-astra",
    tools: TOOLS,
    instructions: INSTRUCTIONS,
    store: true,
    input: [*input, reminder]
  }
  params[:previous_response_id] = previous_id if previous_id
  client.responses.stream_raw(params)
end
```

```
start_response() {
  local remaining current_time request
  remaining=$((delivery_cutoff - SECONDS))
  if [ "$remaining" -le 0 ]; then deliver; exit 0; fi
  rm -f "$work/events"
  mkfifo "$work/events"
  current_time=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  request=$(jq -nc --argjson config "$configuration" --argjson input "$input" \
    --arg previous "$latest_response_id" --arg now "$current_time" '
    $config + {
      input: ($input + [{role: "developer", content: ("Current time: " + $now + ".")}])
    } + (if $previous == "" then {} else {previous_response_id: $previous} end)')
  curl --fail-with-body --silent --show-error --no-buffer --max-time "$remaining" \
    https://api.openai.com/v1/responses \
    -H "Authorization: Bearer $OPENAI_API_KEY" \
    -H "Content-Type: application/json" \
    --data-binary "$request" >"$work/events" &
  stream_pid=$!
  exec 3<"$work/events"
}
```

当智能体询问会议重点时，展示问题并在响应生成之外独立收集回复。收集器在回复到达时返回答案，或在截止时刻返回 `no_answer`，并使用最初的 `call_id` 确保结果始终挂在正确的问题上。

```
def console_replies() -> asyncio.Queue[str]:
    loop = asyncio.get_running_loop()
    replies: asyncio.Queue[str] = asyncio.Queue()

    def read_lines():
        with os.fdopen(
            os.dup(sys.stdin.fileno()), encoding=sys.stdin.encoding
        ) as terminal:
            for line in terminal:
                try:
                    loop.call_soon_threadsafe(replies.put_nowait, line.strip())
                except RuntimeError:
                    return

    Thread(target=read_lines, daemon=True).start()
    return replies

async def collect_reply(call, replies, prompt_lock, reply_cutoff):
    arguments = json.loads(call.arguments)
    answer = ""
    # An expired question keeps the empty answer and returns no_answer.
    with suppress(TimeoutError):
        async with asyncio.timeout_at(reply_cutoff), prompt_lock:
            if asyncio.get_running_loop().time() >= reply_cutoff:
                raise TimeoutError
            print(arguments["question"], file=sys.stderr, flush=True)
            for choice in arguments.get("choices", []):
                print(f"  {choice}", file=sys.stderr, flush=True)
            reply = await replies.get()
            if asyncio.get_running_loop().time() < reply_cutoff:
                answer = reply
    result = (
        {"status": "answered", "answer": answer} if answer else {"status": "no_answer"}
    )
    return {
        "type": "function_call_output",
        "call_id": call.call_id,
        "output": json.dumps(result),
    }
```

```
const terminal = createInterface({ input: process.stdin });
const bufferedReplies: string[] = [];
const pendingReplies = new Map<string, (answer?: string) => void>();
const seenCalls = new Set<string>();
const replyTasks = new Set<Promise<void>>();
const readyResults: OpenAI.Responses.ResponseInput = [];

terminal.on("line", (line) => {
  const waiting = pendingReplies.values().next().value;
  if (waiting) {
    waiting(
      performance.now() < replyLimit ? line.trim() || undefined : undefined
    );
  } else bufferedReplies.push(line.trim());
});

function readReply(callId: string): Promise<string | undefined> {
  return new Promise((resolve) => {
    let timer: ReturnType<typeof setTimeout> | undefined;
    const finish = (answer?: string) => {
      clearTimeout(timer);
      pendingReplies.delete(callId);
      resolve(answer);
    };
    pendingReplies.set(callId, finish);
    timer = setTimeout(finish, Math.max(0, replyLimit - performance.now()));
    if (performance.now() >= replyLimit) finish();
    else if (bufferedReplies.length)
      finish(bufferedReplies.shift() || undefined);
  });
}

function closeQuestions() {
  closed = true;
  for (const finish of pendingReplies.values()) finish();
  terminal.close();
  process.stdin.pause();
}

async function collectReply(call: OpenAI.Responses.ResponseFunctionToolCall) {
  const { question, choices } = JSON.parse(call.arguments);
  console.error(question);
  if (choices?.length) console.error(choices.join(" / "));
  const answer = await readReply(call.call_id);
  if (closed) return;
  readyResults.push({
    type: "function_call_output",
    call_id: call.call_id,
    output: JSON.stringify(
      answer ? { status: "answered", answer } : { status: "no_answer" }
    ),
  });
}
```

```
func consoleReplies(ctx context.Context) <-chan string {
	lines := make(chan string)
	go func() {
		// Leave the channel open on EOF. The reply cutoff resolves unanswered questions.
		scanner := bufio.NewScanner(os.Stdin)
		for scanner.Scan() {
			select {
			case lines <- strings.TrimSpace(scanner.Text()):
			case <-ctx.Done():
				return
			}
		}
	}()
	return lines
}

type questionBox struct {
	lines      <-chan string
	cutoff     time.Time
	promptLock sync.Mutex
	jobs       map[string]<-chan string
}

func (box *questionBox) ask(ctx context.Context, call responses.ResponseFunctionToolCall) error {
	if _, seen := box.jobs[call.CallID]; seen {
		return nil
	}
	var args struct {
		Question string
		Choices  []string
	}
	if err := json.Unmarshal([]byte(call.Arguments), &args); err != nil {
		return err
	}
	if args.Question == "" {
		return errors.New("missing clarification question")
	}
	result := make(chan string, 1)
	box.jobs[call.CallID] = result
	go func() {
		box.promptLock.Lock()
		defer box.promptLock.Unlock()
		replyCtx, cancel := context.WithDeadline(ctx, box.cutoff)
		defer cancel()
		answer := ""
		if replyCtx.Err() == nil {
			fmt.Fprintln(os.Stderr, args.Question)
			for _, choice := range args.Choices {
				fmt.Fprintln(os.Stderr, " ", choice)
			}
			select {
			case line := <-box.lines:
				if time.Now().Before(box.cutoff) {
					answer = line
				}
			case <-replyCtx.Done():
			}
		}
		result <- answer
	}()
	return nil
}
```

```
public record Question(String question, List<String> choices) {}

private final BlockingQueue<String> replies = new LinkedBlockingQueue<>();
private final BlockingQueue<ResponseInputItem> readyResults = new LinkedBlockingQueue<>();
private final Set<String> seenCalls = ConcurrentHashMap.newKeySet();
private final ExecutorService replyWorker = Executors.newSingleThreadExecutor();

private void collectReply(ResponseFunctionToolCall call) {
  try {
    var question = call.arguments(Question.class);
    System.err.println(question.question());
    if (question.choices() != null) System.err.println(String.join(" / ", question.choices()));
    long remaining = Math.max(0, replyLimit - System.nanoTime());
    String answer = remaining == 0 ? null : replies.poll(remaining, TimeUnit.NANOSECONDS);
    if (System.nanoTime() >= replyLimit) answer = null;
    if (closed.get()) return;
    var result =
        answer == null || answer.isBlank()
            ? Map.of("status", "no_answer")
            : Map.of("status", "answered", "answer", answer);
    readyResults.add(
        ResponseInputItem.ofFunctionCallOutput(
            ResponseInputItem.FunctionCallOutput.builder()
                .callId(call.callId())
                .output(new JsonMapper().writeValueAsString(result))
                .build()));
  } catch (InterruptedException ignored) {
    Thread.currentThread().interrupt();
  } catch (Exception error) {
    if (!closed.get()) {
      replyError.set(new IllegalStateException("Could not collect the reply", error));
      closeStream();
    }
  }
}

private void startInputReader() {
  var input =
      new Thread(
          () -> {
            try {
              var reader = new BufferedReader(new InputStreamReader(System.in));
              String line;
              while (!closed.get() && (line = reader.readLine()) != null)
                replies.add(line.trim());
            } catch (java.io.IOException error) {
              System.err.println("Input closed: " + error.getMessage());
            }
          });
  input.setDaemon(true);
  input.start();
}

private void closeQuestions() {
  closed.set(true);
  replyWorker.shutdownNow();
}
```

```
def read_answer(arguments, input_lock, cutoff)
  remaining = cutoff - Time.now
  return if remaining <= 0

  Timeout.timeout(remaining) do
    input_lock.synchronize do
      return if Time.now >= cutoff

      warn arguments.fetch("question")
      Array(arguments["choices"]).each { |choice| warn "  #{choice}" }
      line = $stdin.gets
      sleep([cutoff - Time.now, 0].max) if line.nil?
      line&.strip if Time.now < cutoff
    end
  end
rescue Timeout::Error
  nil
end

def start_question(call, input_lock, cutoff)
  Thread.new do
    answer = read_answer(JSON.parse(call.arguments), input_lock, cutoff)
    result = { status: "no_answer" }
    unless answer.nil? || answer.empty?
      result = {
        status: "answered",
        answer: answer
      }
    end
    {
      type: "function_call_output",
      call_id: call.call_id,
      output: JSON.generate(result)
    }
  end
end
```

```
# Buffer terminal replies independently of the event stream.
next_reply=1
(
  number=1
  while IFS= read -r line || [ -n "$line" ]; do
    printf '%s\n' "$line" >"$work/incoming"
    mv "$work/incoming" "$work/reply-$number"
    number=$((number + 1))
  done
) <&4 &
reader_pid=$!

register_question() {
  local call=$1 call_id
  call_id=$(jq -r '.call_id' <<<"$call")
  if jq -e --arg id "$call_id" 'has($id)' <<<"$seen" >/dev/null; then return; fi
  seen=$(jq -c --arg id "$call_id" '.[$id] = true' <<<"$seen")
  pending=$(jq -c --arg id "$call_id" --argjson call "$call" '.[$id] = $call' <<<"$pending")
  if [ "$SECONDS" -lt "$reply_cutoff" ]; then
    jq -r '.arguments | fromjson | .question, (.choices[]? // empty)' <<<"$call" >&2
  fi
}

collect_replies() {
  local call_id answer result
  while :; do
    call_id=$(jq -r 'keys_unsorted[0] // empty' <<<"$pending")
    if [ -z "$call_id" ]; then break; fi
    answer=""
    if [ "$SECONDS" -lt "$reply_cutoff" ]; then
      if [ ! -f "$work/reply-$next_reply" ]; then break; fi
      IFS= read -r answer <"$work/reply-$next_reply"
      next_reply=$((next_reply + 1))
    fi
    if [ "$SECONDS" -ge "$reply_cutoff" ]; then answer=""; fi
    result=$(jq -nc --arg answer "$answer" '
      if $answer == "" then {status: "no_answer"}
      else {status: "answered", answer: $answer} end')
    ready=$(jq -c --arg id "$call_id" --arg result "$result" '. + [{
      type: "function_call_output", call_id: $id, output: $result
    }]' <<<"$ready")
    pending=$(jq -c --arg id "$call_id" 'del(.[$id])' <<<"$pending")
  done
}
```

完整问题一出现在[响应流](https://developers.openai.com/api/docs/guides/streaming-responses)中，就立即启动输入收集器。在用户思考期间持续读取事件，让模型能够继续它的网络调研。

当一个响应完成时，保存其 ID 供下一次请求使用，并保留任何已完成的简报用于交付。事件处理器还会记录响应 ID 以便清理。

```
def final_text(response: Response) -> str:
    return "\n".join(
        part.text
        for item in response.output
        if item.type == "message"
        and item.status == "completed"
        and item.phase in (None, "final_answer")
        for part in item.content
        if part.type == "output_text"
    )

async def read_response(stream, state, replies, prompt_lock, reply_cutoff):
    async with stream:
        async for event in stream:
            if event.type == "response.created":
                state.response_ids.append(event.response.id)
            elif event.type == "response.output_item.done":
                call = event.item
                if (
                    isinstance(call, ResponseFunctionToolCall)
                    and call.name == "request_user_input_async"
                    and call.call_id not in state.seen_calls
                ):
                    state.seen_calls.add(call.call_id)
                    state.questions[call.call_id] = asyncio.create_task(
                        collect_reply(call, replies, prompt_lock, reply_cutoff)
                    )
            elif event.type == "response.completed":
                state.latest_response_id = event.response.id
                answer = final_text(event.response)
                state.saved_answer = answer or state.saved_answer
                # Give the transport a moment to finish after the terminal event.
                with suppress(TimeoutError):
                    async with asyncio.timeout(1):
                        async for _ in stream:
                            continue
                return answer
            elif event.type in ("response.failed", "response.incomplete", "error"):
                raise RuntimeError(f"Meeting briefing stopped: {event.type}")
    raise RuntimeError("The response stream closed before completion.")
```

```
async function consumeEvents(
  stream: AsyncIterable<OpenAI.Responses.ResponseStreamEvent>
) {
  for await (const event of stream) {
    if (event.type === "response.created") responseIds.add(event.response.id);
    if (
      event.type === "response.output_item.done" &&
      event.item.type === "function_call" &&
      event.item.name === "request_user_input_async" &&
      !seenCalls.has(event.item.call_id)
    ) {
      seenCalls.add(event.item.call_id);
      // Continue consuming events while the terminal waits for a reply.
      const task = collectReply(event.item).catch((error: unknown) => {
        replyError = error;
        requests.abort();
      });
      replyTasks.add(task);
    }
    if (event.type === "response.completed") {
      latestResponseId = event.response.id;
      const answer = event.response.output
        .filter(
          (item) =>
            item.type === "message" &&
            item.status === "completed" &&
            item.phase !== "commentary"
        )
        .flatMap((item) => (item.type === "message" ? item.content : []))
        .filter((part) => part.type === "output_text")
        .map((part) => part.text)
        .join("\n");
      if (answer) finalAnswer = answer;
      return answer;
    }
    if (
      event.type === "response.failed" ||
      event.type === "response.incomplete"
    ) {
      throw new Error(`Response did not complete: ${event.type}`);
    }
    if (event.type === "error") throw new Error(event.message);
  }
  throw new Error("The stream closed before response completion");
}
```

```
func finalText(response responses.Response) string {
	var parts []string
	for _, item := range response.Output {
		if item.Type != "message" {
			continue
		}
		message := item.AsMessage()
		if message.Role != "assistant" || message.Status != "completed" || (message.Phase != "" && message.Phase != "final_answer") {
			continue
		}
		for _, part := range message.Content {
			if part.Type == "output_text" {
				parts = append(parts, part.Text)
			}
		}
	}
	return strings.Join(parts, "\n")
}

type progress struct {
	latestID, savedAnswer string
	responseIDs           map[string]bool
}

func (s *progress) consume(ctx context.Context, stream *ssestream.Stream[responses.ResponseStreamEventUnion], box *questionBox) (string, error) {
	defer stream.Close()
	for stream.Next() {
		event := stream.Current()
		switch event.Type {
		case "response.created":
			s.responseIDs[event.Response.ID] = true
		case "response.output_item.done":
			if event.Item.Type == "function_call" {
				call := event.Item.AsFunctionCall()
				if call.Name == "request_user_input_async" {
					if err := box.ask(ctx, call); err != nil {
						return "", err
					}
				}
			}
		case "response.completed":
			s.latestID = event.Response.ID
			s.responseIDs[s.latestID] = true
			answer := finalText(event.Response)
			if answer != "" {
				s.savedAnswer = answer
			}
			return answer, nil
		case "response.failed", "response.incomplete", "error":
			return "", fmt.Errorf("response stopped: %s", event.Type)
		}
	}
	if err := stream.Err(); err != nil {
		return "", err
	}
	return "", errors.New("stream closed before response.completed")
}
```

```
private String consumeEvents(AsyncStreamResponse<ResponseStreamEvent> stream) {
  var answerReady = new CompletableFuture<String>();
  stream
      .onCompleteFuture()
      .whenComplete(
          (ignored, error) -> {
            if (!answerReady.isDone()) {
              answerReady.completeExceptionally(
                  error != null
                      ? error
                      : new IllegalStateException(
                          "The stream closed before response completion"));
            }
          });
  stream.subscribe(
      new AsyncStreamResponse.Handler<>() {
        @Override
        public void onNext(ResponseStreamEvent event) {
          event.created().ifPresent(created -> responseIds.add(created.response().id()));
          event
              .outputItemDone()
              .flatMap(done -> done.item().functionCall())
              .ifPresent(
                  call -> {
                    if (call.name().equals("request_user_input_async")
                        && seenCalls.add(call.callId())) {
                      // Collect the reply separately while this handler consumes events.
                      replyWorker.submit(() -> collectReply(call));
                    }
                  });
          event
              .completed()
              .ifPresent(
                  completed -> {
                    latestResponseId = completed.response().id();
                    String answer =
                        completed.response().output().stream()
                            .flatMap(item -> item.message().stream())
                            .filter(message -> message.status().toString().equals("completed"))
                            .filter(
                                message ->
                                    !message
                                        .phase()
                                        .map(phase -> phase.toString().equals("commentary"))
                                        .orElse(false))
                            .flatMap(message -> message.content().stream())
                            .flatMap(content -> content.outputText().stream())
                            .map(text -> text.text())
                            .collect(Collectors.joining("\n"));
                    if (!answer.isBlank()) finalAnswer = answer;
                    answerReady.complete(answer);
                  });
          if (event.failed().isPresent()
              || event.incomplete().isPresent()
              || event.error().isPresent()) {
            answerReady.completeExceptionally(
                new IllegalStateException("Response did not complete: " + event));
          }
        }

        @Override
        public void onComplete(Optional<Throwable> error) {
          if (!answerReady.isDone()) {
            answerReady.completeExceptionally(
                error.orElseGet(
                    () ->
                        new IllegalStateException(
                            "The stream closed before response completion")));
          }
        }
      });
  return answerReady.join();
}
```

```
def final_text(item)
  return unless item.is_a?(OpenAI::Models::Responses::ResponseOutputMessage)
  return unless item.role.to_s == "assistant" && item.status.to_s == "completed"
  return unless item.phase.nil? || item.phase.to_s == "final_answer"

  text = item.content.filter_map { |part| part.text if part.is_a?(OpenAI::Models::Responses::ResponseOutputText) }.join("\n")
  text unless text.empty?
end

def consume(stream, state, jobs, seen, input_lock, cutoff)
  stream.each do |event|
    case event
    when OpenAI::Models::Responses::ResponseCreatedEvent
      state[:ids][event.response.id] = true
    when OpenAI::Models::Responses::ResponseOutputItemDoneEvent
      item = event.item
      if item.is_a?(OpenAI::Models::Responses::ResponseFunctionToolCall) &&
         item.name == "request_user_input_async" && !seen.key?(item.call_id)
        seen[item.call_id] = true
        jobs[item.call_id] = start_question(item, input_lock, cutoff)
      end
    when OpenAI::Models::Responses::ResponseCompletedEvent
      state[:ids][event.response.id] = true
      state[:latest_id] = event.response.id
      answer = event.response.output.filter_map { |item| final_text(item) }.join("\n")
      state[:saved_answer] = answer unless answer.empty?
      return answer
    when OpenAI::Models::Responses::ResponseFailedEvent,
        OpenAI::Models::Responses::ResponseIncompleteEvent,
        OpenAI::Models::Responses::ResponseErrorEvent
      raise "Response stopped: #{event.type}"
    end
  end
  raise "The stream closed before response.completed."
end
```

```
read_response() {
  local chunk buffer="" line event event_type id
  current_answer=""
  while :; do
    chunk=""
    if IFS= read -r -t 1 -u 3 chunk; then
      line="$buffer$chunk"
      buffer=""
      if [[ "$line" == 'data: '* && "$line" != 'data: [DONE]' ]]; then
        event=${line#data: }
        event_type=$(jq -r '.type' <<<"$event")
        if [ "$event_type" = response.created ]; then
          id=$(jq -er '.response.id' <<<"$event")
          owned=$(jq -c --arg id "$id" 'if index($id) then . else . + [$id] end' <<<"$owned")
        elif [ "$event_type" = response.output_item.done ] && \
          jq -e '.item.type == "function_call" and .item.name == "request_user_input_async"' \
            <<<"$event" >/dev/null; then
          register_question "$(jq -c '.item' <<<"$event")"
        elif [ "$event_type" = response.completed ]; then
          latest_response_id=$(jq -er '.response.id' <<<"$event")
          current_answer=$(jq -r '[.response.output[] |
            select(.type == "message" and .status == "completed" and
              (.phase == "final_answer" or .phase == null)) |
            .content[] | select(.type == "output_text") | .text] | join("\n")' <<<"$event")
          if [ -n "$current_answer" ]; then
            printf '%s\n' "$current_answer" >"$work/candidate.txt"
            mv "$work/candidate.txt" "$work/final.txt"
          fi
          collect_replies
          if wait "$stream_pid"; then :
          else
            status=$?
            if [ "$status" -eq 28 ]; then deliver; exit 0; fi
            return "$status"
          fi
          stream_pid=""
          exec 3<&-
          return
        elif [[ "$event_type" == response.failed || "$event_type" == response.incomplete || "$event_type" == error ]]; then
          printf 'Meeting briefing stopped: %s\n' "$event_type" >&2
          return 1
        fi
      fi
    else
      buffer="$buffer$chunk"
      if ! kill -0 "$stream_pid" 2>/dev/null; then
        if wait "$stream_pid"; then :
        else
          status=$?
          if [ "$status" -eq 28 ]; then deliver; exit 0; fi
        fi
        printf '%s\n' 'The response stream closed before completion.' >&2
        return 1
      fi
    fi
    collect_replies
  done
}
```

调研期间到达的回复应当影响下一版简报。每个响应结束后，收集所有就绪的工具结果，并通过请求辅助函数发送——它会附加新的时间提醒。使用最近完成的响应 ID 作为 [`previous_response_id`](https://developers.openai.com/api/docs/guides/conversation-state#passing-context-from-the-previous-response)，即使某个结果属于更早响应中的问题也应如此。

保持请求串行，让每次请求都建立在最新的对话状态之上。如果简报已完成且没有就绪的结果，就交付简报并关闭待处理的问题。否则，带着更新后的时间继续工作，不等待回答。

```
async def run_loop(input_items, state, replies, reply_cutoff, delivery_cutoff):
    prompt_lock = asyncio.Lock()
    while True:
        stream = await start_response(
            input_items, state.latest_response_id, delivery_cutoff
        )
        answer = await read_response(stream, state, replies, prompt_lock, reply_cutoff)
        await asyncio.sleep(0)  # Let ready input handlers finish.
        input_items = []
        for call_id, task in list(state.questions.items()):
            if task.done():
                input_items.append(task.result())
                del state.questions[call_id]
        if input_items:
            continue  # Incorporate replies that arrived during generation.
        if answer:
            return answer
        input_items = [
            {
                "role": "developer",
                "content": "Continue working on the briefing while replies are pending.",
            }
        ]
```

```
async function runLoop() {
  let nextInput = initialInput;
  while (!delivered) {
    const answer = await consumeEvents(await request(nextInput));
    if (replyError) throw replyError;
    nextInput = readyResults.splice(0);
    if (nextInput.length > 0) continue;
    if (answer) {
      closeQuestions();
      deliver(answer);
    }
    // With no final answer or ready result, the next request continues work.
    // It receives a fresh clock message without waiting for pending replies.
  }
}
```

```
func (box *questionBox) ready() (responses.ResponseInputParam, error) {
	var input responses.ResponseInputParam
	for callID, job := range box.jobs {
		if job == nil {
			continue
		}
		select {
		case answer := <-job:
			result := map[string]string{"status": "no_answer"}
			if answer != "" {
				result["status"], result["answer"] = "answered", answer
			}
			output, err := json.Marshal(result)
			if err != nil {
				return nil, err
			}
			item := responses.ResponseInputItemParamOfFunctionCallOutput(string(output))
			item.OfFunctionCallOutput.CallID = openai.String(callID)
			input = append(input, item)
			box.jobs[callID] = nil // Keep the ID so a replay cannot submit it twice.
		default:
		}
	}
	return input, nil
}

func (s *progress) prepare(ctx context.Context, client *openai.Client, input responses.ResponseInputParam, box *questionBox) (string, error) {
	for ctx.Err() == nil {
		stream := startResponse(ctx, client, input, s.latestID)
		answer, err := s.consume(ctx, stream, box)
		if err != nil {
			return "", err
		}
		next, err := box.ready()
		if err != nil {
			return "", err
		}
		if len(next) > 0 {
			input = next
			continue
		}
		if answer != "" {
			return answer, nil
		}
		input = responses.ResponseInputParam{responses.ResponseInputItemParamOfMessage(
			"Continue preparing the briefing using the context available.", "developer")}
	}
	return "", ctx.Err()
}
```

```
private void runLoop() {
  List<ResponseInputItem> nextInput = initialInput;
  while (!delivered.get()) {
    String answer;
    var stream = request(nextInput);
    try {
      streamRef.set(stream);
      if (expired.get()) return;
      answer = consumeEvents(stream);
    } finally {
      streamRef.set(null);
      stream.close();
    }
    if (replyError.get() != null) throw replyError.get();
    nextInput = new ArrayList<>();
    readyResults.drainTo(nextInput);
    if (!nextInput.isEmpty()) continue;
    if (!answer.isBlank()) {
      closeQuestions();
      deliver(answer);
    }
    // Otherwise continue work with a fresh clock message, without waiting for input.
  }
}
```

```
def prepare(client, state, jobs, times)
  input = [user_request(times[:meeting], times[:delivery])]
  seen = {}
  input_lock = Mutex.new
  loop do
    stream = start_response(client, input, state[:latest_id])
    begin
      answer = consume(stream, state, jobs, seen, input_lock, times[:reply])
    ensure
      stream.close
    end
    ready = jobs.keys.reject { |call_id| jobs.fetch(call_id).alive? }
    input.replace(ready.map { |call_id| jobs.delete(call_id).value })
    next unless input.empty?
    return answer unless answer.empty?

    input << {
      role: "developer",
      content: "Continue preparing the briefing using the context available."
    }
  end
end
```

```
while [ "$SECONDS" -lt "$delivery_cutoff" ]; do
  start_response
  read_response
  collect_replies
  if [ "$(jq length <<<"$ready")" -gt 0 ]; then
    input="$ready"
    ready='[]'
    continue
  fi
  if [ -n "$current_answer" ]; then deliver; exit 0; fi
  input='[{"role":"developer","content":"Continue working on the briefing while replies are pending."}]'
done
deliver
```

由一个应用级计时器强制执行简报截止时间，保住用户的审阅时间。把计时器应用于整个循环，包括 API 请求和流消费。

到达截止时间时，停止进行中的请求并交付已保存的简报，或报告尚无经过核实的发现。交付之后，关闭待处理的输入处理器并[删除已存储的响应](https://developers.openai.com/api/reference/resources/responses/methods/delete)。

```
async def main():
    state = State()
    replies = console_replies()
    input_items, reply_cutoff, delivery_cutoff = configure_task()
    async with client:
        try:
            async with asyncio.timeout_at(delivery_cutoff):
                answer = await run_loop(
                    input_items, state, replies, reply_cutoff, delivery_cutoff
                )
            print(answer, flush=True)
        except (TimeoutError, APITimeoutError):
            print(
                state.saved_answer
                or "No verified findings were available by the deadline.",
                flush=True,
            )
        finally:
            for task in state.questions.values():
                task.cancel()
            await asyncio.gather(*state.questions.values(), return_exceptions=True)
            for response_id in reversed(state.response_ids):
                try:
                    await client.responses.delete(response_id, timeout=10)
                except OpenAIError as error:
                    print(f"Could not delete {response_id}: {error}", file=sys.stderr)


if __name__ == "__main__":
    asyncio.run(main())
```

```
function deliver(text: string) {
  if (delivered) return;
  delivered = true;
  console.log(text);
}

const deliveryTimer = setTimeout(
  () => {
    deadlineReached = true;
    deliver(
      finalAnswer || "No results were verified by the briefing deadline."
    );
    closeQuestions();
    requests.abort();
  },
  Math.max(0, deliveryLimit - performance.now())
);

try {
  await runLoop();
} catch (error) {
  if (!deadlineReached) throw replyError || error;
} finally {
  clearTimeout(deliveryTimer);
  closeQuestions();
  requests.abort();
  await Promise.allSettled(replyTasks);
  const cleanup = await Promise.allSettled(
    [...responseIds].map((id) => client.responses.delete(id))
  );
  const failures = cleanup.filter((result) => result.status === "rejected");
  if (failures.length) {
    console.error("Could not delete every stored response", failures);
    process.exitCode = 1;
  }
}
```

```
func run(client *openai.Client) error {
	meeting, delivery, cutoff := deadlines(time.Now())
	ctx, cancel := context.WithDeadline(context.Background(), delivery)
	defer cancel()
	state := progress{responseIDs: map[string]bool{}}
	box := questionBox{lines: consoleReplies(ctx), cutoff: cutoff, jobs: map[string]<-chan string{}}
	answer, err := state.prepare(ctx, client, userRequest(meeting, delivery), &box)
	if errors.Is(ctx.Err(), context.DeadlineExceeded) {
		answer, err = state.savedAnswer, nil
		if answer == "" {
			answer = "No verified findings were available by the deadline."
		}
	}
	if err == nil {
		fmt.Println(answer)
	}
	cancel()
	os.Stdin.Close()
	for id := range state.responseIDs {
		cleanup, stop := context.WithTimeout(context.Background(), 10*time.Second)
		deleteErr := client.Responses.Delete(cleanup, id)
		stop()
		err = errors.Join(err, deleteErr)
	}
	return err
}
```

```
private final ScheduledExecutorService timers = Executors.newSingleThreadScheduledExecutor();

private void deliver(String text) {
  if (delivered.compareAndSet(false, true)) System.out.println(text);
}

private void closeStream() {
  var stream = streamRef.getAndSet(null);
  if (stream != null) stream.close();
}

private void run() {
  startInputReader();
  var deliveryTimer =
      timers.schedule(
          () -> {
            expired.set(true);
            deliver(
                finalAnswer.isBlank()
                    ? "No results were verified by the briefing deadline."
                    : finalAnswer);
            closeQuestions();
            closeStream();
          },
          Math.max(0, deliveryLimit - System.nanoTime()),
          TimeUnit.NANOSECONDS);
  try {
    runLoop();
  } catch (RuntimeException error) {
    if (!expired.get()) throw error;
  } finally {
    deliveryTimer.cancel(false);
    closeQuestions();
    closeStream();
    timers.shutdownNow();
    RuntimeException cleanupFailure = null;
    for (String id : responseIds) {
      try {
        client.responses().delete(id);
      } catch (RuntimeException error) {
        if (cleanupFailure == null)
          cleanupFailure = new IllegalStateException("Could not delete every stored response");
        cleanupFailure.addSuppressed(error);
      }
    }
    client.close();
    if (cleanupFailure != null) throw cleanupFailure;
  }
}
```

```
times = deadlines(Time.now.utc)
state = {
  ids: {},
  latest_id: nil,
  saved_answer: nil
}
jobs = {}
begin
  answer = Timeout.timeout(times[:delivery] - Time.now) do
    prepare(client, state, jobs, times)
  end
  puts answer
rescue Timeout::Error
  puts(state[:saved_answer] || "No verified findings were available by the deadline.")
ensure
  $stdout.flush
  jobs.each_value(&:kill)
  state[:ids].each_key do |id|
    client.responses.delete(id)
  rescue OpenAI::Errors::APIError => error
    warn "Could not delete response #{id}: #{error.message}"
  end
end
```

```
cleanup() {
  local exit_status=$?
  trap - EXIT TERM
  for pid in "$stream_pid" "$timer_pid" "$reader_pid"; do
    if [ -n "$pid" ]; then
      kill "$pid" 2>/dev/null || true
      wait "$pid" 2>/dev/null || true
    fi
  done
  while IFS= read -r response_id; do
    curl --fail-with-body --silent --show-error --max-time 10 -X DELETE \
      "https://api.openai.com/v1/responses/$response_id" \
      -H "Authorization: Bearer $OPENAI_API_KEY" >/dev/null || exit_status=1
  done < <(jq -r 'reverse[]' <<<"$owned")
  rm -rf "$work"
  exit "$exit_status"
}

deliver() {
  if mkdir "$work/delivered" 2>/dev/null; then
    if [ -s "$work/final.txt" ]; then cat "$work/final.txt"
    else printf '%s\n' 'No verified findings were available by the deadline.'
    fi
  fi
}

trap cleanup EXIT
trap 'exit 0' TERM
(
  sleep "$((delivery_cutoff - SECONDS))" &
  sleep_pid=$!
  trap 'kill "$sleep_pid" 2>/dev/null || true; wait "$sleep_pid" 2>/dev/null || true; exit 0' TERM
  wait "$sleep_pid"
  deliver
  kill -TERM "$$"
) &
timer_pid=$!
```

## 结语

个人智能体有时需要在截止时间前完成工作。理想情况下它们会请求澄清以改进结果，但即使没有澄清，它们也仍需要完成有价值的工作。

我们为智能体设定了截止时间，并启用了时间感知，帮助它决定是继续调查、核实某个发现，还是开始撰写。异步函数工具让它能在用户思考问题期间继续调研。即使问题没有得到回答，智能体仍有足够的上下文写出一份有用的会议简报。

ChatGPT 和其他智能体框架都使用这一模式：在向用户请求澄清的同时继续工作。我们希望 Agents API 中加入的时间感知能帮助你亲手构建这一模式。[欢迎告诉我们你构建了什么](https://x.com/OpenAIDevs)！
