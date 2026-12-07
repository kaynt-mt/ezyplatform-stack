# EzyAgent Chat verification evidence — 2026-12-07

Evidence status: excerpts from the isolated sandbox verification. Credentials, access tokens, session identifiers, private machine paths, and user-specific secrets are intentionally omitted or redacted. Loopback ports are the repository-standard sandbox endpoints.

## Happy-path provider and widget evidence

Observed browser/socket sequence:

1. `POST /ezylogin/api/v1/open-register` returned HTTP 200.
2. Browser opened the websocket endpoint and completed handshake.
3. Socket login succeeded with `socketUserType=USER` and a server-generated socket UUID.
4. `APP_ACCESS ["ezychat"]` returned `[2,"ezychat",[]]`.
5. `POST /ezychat/api/v1/support/channels/add?profile=<embedKey>` returned HTTP 200 and created the support channel.
6. A socket `message` command sent `ping agent verification`.
7. The server pushed the user message, then `botTyping`, then a final `CHAT_BOT` message.
8. The widget displayed `MOCK_AI_ANSWER: ping agent verification`.

Mock OpenAI-compatible provider captured this request shape:

```json
{
  "model": "mock-gpt",
  "stream": true,
  "max_completion_tokens": 256,
  "messages": [
    {"role":"system","content":"You are a verifier"},
    {"role":"user","content":"ping agent verification"}
  ]
}
```

The provider endpoint also received an Authorization header. No real provider credential was used.

Persistence evidence:

```text
user message:  sender_type=USER sender_id=<guest> message_type=NORMAL content_type=TEXT
bot answer:    sender_type=USER sender_id=1 message_type=CHAT_BOT content_type=JSON
bot payload:   {"contentType":"MARKDOWN","content":"MOCK_AI_ANSWER: ping agent verification","metadata":{}}
```

## Socket negative/authorization probes

Invalid access token probe:

```text
SENT [20,["chat","username","",{"accessToken":"invalid-token"}]]
RECV [21,[4,"invalid token"]]
CLOSE 1005
```

Unauthenticated message probe:

```text
SENT [31,[2,["message",{"channelId":1,"message":"unauthenticated probe","repliedMessageId":0}]]]
CLOSE 1005
```

Valid authenticated non-member probes:

```text
SENT [31,[2,["message",{"channelId":1,"message":"cross channel probe","repliedMessageId":0}]]]
RECV [31,[2,["err",[404,"channelNotFound"]]]]

SENT [31,[2,["message",{"channelId":999999,"message":"missing channel probe","repliedMessageId":0}]]]
RECV [31,[2,["err",[404,"channelNotFound"]]]]
```

## Skill-scoped MCP/tool-loop evidence

A published test skill allowed only `search_knowledge_data_list` and was linked to the second chat profile. The controlled mock provider returned an OpenAI-style `tool_calls` response for that tool.

Observed provider-call sequence:

```text
request 1: roles=[system,user], tools=[search_knowledge_data_list]
request 2: roles=[system,user,assistant,tool], tools=[search_knowledge_data_list]
```

The second request contained the executed tool result. With `dataSource` empty, the tool result was:

```text
Error: knowledge data source not found
```

After setting `dataSource=DEFAULT`, the tool result became:

```text
No article found.
{"dataList":[]}
```

The final widget-visible answer contained the mock provider's final content derived from that tool result. This proves the platform executed the built-in knowledge tool through the tool loop; the empty article list is expected because the sandbox had no knowledge articles.

## Multi-profile boundary evidence

Two separate support channels used two separate chat profiles:

```text
channel 1 -> chat_profile_id=1 -> model mock-gpt, system "You are a verifier"
channel 2 -> chat_profile_id=2 -> model mock-gpt-2, system "You are agent two"
```

The mock provider received the expected model/system prompt for each channel. However, both bot answers used the same sender identity:

```text
sender_type=USER
sender_id=1
senderDisplayName=Chat Bot
message_type=CHAT_BOT
```

## Admin test-chat contract analysis

Bytecode and live-probe evidence for EzyAI 0.2.0:

- `AdminApiAIChatServiceController` accepts `AdminChatRequest(profileName, model, systemMessage, maxTokens, messages)`.
- The controller passes `profile=null` into the converter.
- The converter only copies `systemMessage` and `messages` into `ChatBotRequestModel`.
- `AbstractAIChatService.createInputStream` immediately dereferences `request.getProfile().getId()` to resolve the API key.
- A valid UI-shaped request therefore fails before any provider call.
- Error conversion itself throws, producing HTTP 200 `text/event-stream` with zero SSE bytes.
- Observed live: `POST /ezyai/api/v1/ai-chat-services/CHATGPT/chat/stream` with the UI-shaped payload returned HTTP 200 and an empty body; the mock provider received no request. An SDK-shaped payload returned HTTP 400 because the endpoint contract is `AdminChatRequest`, not the SDK model.
