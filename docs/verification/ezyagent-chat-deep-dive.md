# Deep-dive: “EzyAgent Chat” trên EzyPlatform

Ngày nghiên cứu: 2026-12-07  
Phạm vi: cơ chế agent chat dựa trên **EzyChat 0.4.1 + EzyAI 0.2.0**, đối chiếu tài liệu chính thức, corpus đã verify, artifact bytecode và migration SQL.

> Public-repo note: tài liệu này cố ý không chứa credential, access token, session link, private machine path, hoặc secret sandbox. Các địa chỉ `127.0.0.1`/ports là sandbox local chuẩn của repository.

## 0. Kết luận phạm vi

Không thấy marketplace item nào tên `ezyagent` trong catalog public gồm 65 item tại thời điểm kiểm tra. Trong ngữ cảnh EzyPlatform, “agent chat” hiện là **tổ hợp EzyChat + EzyAI**:

- **EzyChat** là conversation substrate: channel, member, message, widget, socket realtime, hồ sơ chat, quota, webhook, human support.
- **EzyAI** là agent/AI layer: provider adapters, profile/API key, skill/system prompt, tool calling theo MCP-style events, knowledge lookup/RAG, topic guard.
- Nếu xây plugin riêng tên `ezyagent`, plugin này nên là **lớp orchestration/agent governance phía trên**, không nên viết lại chat hay lưu API key provider.

Nhãn evidence dùng trong tài liệu:

- ✅ đã có evidence runtime hoặc bytecode trực tiếp trong nghiên cứu này/corpus.
- 🫙 artifact-only: có class/migration/tài liệu nhưng chưa chạy end-to-end.
- ❓ chưa verify đầy đủ.

---

## 1. Bức tranh kiến trúc đã xác nhận

```text
Browser/widget/admin/supporter
        |
        v
EzyChat web/admin/socket lanes
        |
        v
EzyChat SDK: channel + member + message + profile + ChatBotServiceManager
        |
        | ChatBotService SPI
        v
EzyAI socket/admin/web implementations
        |
        +--> AI providers: CHATGPT, CLAUDE, DEEPSEEK, GEMINI, GROK, QWEN
        |
        +--> MCP-style tools từ các plugin/app trong cùng socket zone
        |
        +--> knowledge data: posts/products/custom sources
```

Evidence chính:

- ✅ EzyChat SDK có `ChatBotService`, `ChatBotRequestModel`, `ChatBotOutputStream`, `ChatBotAnswerModel`, `ChatBotServiceManager`, `ChatBotAnswerService`.
- ✅ `ezyai-socket-plugin` chứa các implementation socket cho 6 provider: `SocketChatGptChatService`, `SocketClaudeChatService`, `SocketDeepSeekChatService`, `SocketGeminiChatService`, `SocketGrokChatService`, `SocketQwenChatService`.
- ✅ Bytecode `SocketPluginEzyAIServerReadyController` xác nhận: khi socket server ready, plugin lấy app context `ezychat`, lấy `ChatBotServiceManager` từ app đó và gọi `addChatBotServices(...)` với mọi bean `ChatBotService` của EzyAI.
- ✅ Cùng controller đó quét mọi plugin/app context trong zone để gom `SocketEventHandlerManager` cho MCP tool aggregation.

---

## 2. Luồng một lượt agent chat

### 2.1. Điều kiện để bot trả lời

Bytecode `ChatBotAnswerService.answerIfNeed(...)` cho thấy bot chỉ được kích hoạt khi:

1. Có `chatBotUserId` cấu hình.
2. Người gửi không phải là bot.
3. Người gửi không phải admin-type của chat.
4. Người gửi không phải customer-service staff trong channel.
5. Bot đang là member của channel.
6. Có ít nhất một `ChatBotService` đăng ký.
7. Reply quota của user còn hiệu lực.
8. Channel resolve được chat profile hoặc default chatbot profile/service.

Ý nghĩa thiết kế:

- Có chống vòng lặp cơ bản: bot không trả lời chính bot.
- Human handoff thủ công hoạt động vì nhân viên support không trigger bot.
- Chatbot là member thật trong channel, nhưng hiện chỉ là **một bot identity hệ thống**, chưa phải nhiều agent first-class độc lập.

### 2.2. Chọn profile/service

Thứ tự đã xác nhận:

1. Nếu channel có activated chat profile → dùng profile đó.
2. Nếu không, lấy default service name từ `ezychat_chat_bot_service_name`.
3. Nếu service có default profile → dùng profile `ACTIVATED` đó.
4. Nếu không có default profile, tạo model tối thiểu chỉ với service name.
5. Gọi `ChatBotServiceManager.chatStreamAsync(serviceName, request, handler)`.

Profile EzyChat chứa sẵn các trường AI: `systemMessage`, `chatBotServiceName`, `aiEndpoint`, `aiModel`, `aiMaxTokens`, `aiTimeoutInSecond`, `aiDatasource`.

### 2.3. Context gửi cho AI

`ChatBotAnswerService` lấy N tin nhắn gần nhất theo `ezychat_chat_bot_message_limit`. Converter xác nhận:

- tin nhắn do bot gửi → role `assistant`;
- mọi tin nhắn còn lại → role `user`;
- nếu message type là `CHAT_BOT`, nội dung JSON được mở ra để lấy `content` và metadata reference trước khi đưa lại vào context.

Đây là cơ chế tốt cho continuity, nhưng cũng có nghĩa metadata/tool nguồn tham khảo có thể ảnh hưởng context sau đó.

### 2.4. EzyAI xử lý agentic loop

`AbstractAIChatService` xác nhận cơ chế:

1. Đọc profile, API key, skill IDs, skill content, allowed tools.
2. Ghép system message theo thứ tự: skill prompts → system message request → topic guard instruction.
3. Nếu có tool được phép:
   - gọi provider non-streaming;
   - đọc tool calls;
   - gọi tool nội bộ qua `McpAIChatToolProvider`;
   - thêm assistant/tool-result messages;
   - lặp tối đa `ezyai_max_allowed_tool_interactions` lần, mặc định 2.
4. Cuối cùng gọi provider streaming; nếu có tools thì vòng stream cuối thêm `tool_choice=none` để buộc trả lời bằng text.
5. Token usage các vòng tool được cộng dồn; metadata tool được gộp vào answer metadata.
6. Lỗi mạng transient được retry tối đa 3 lần, cách nhau 500ms; lỗi xác thực/request không retry.

---

## 3. MCP-style tool boundary — điểm mạnh lớn nhất

### 3.1. Cách tool được phát hiện

Bytecode `McpAIChatToolProvider` xác nhận:

- schema tool là các event kết thúc `_mcp_tool_schema_event`;
- executor tool là các event kết thúc `_mcp_tool_event`;
- tên tool public là prefix trước suffix;
- provider đọc schema bằng cách gọi schema handler với null-object;
- input schema theo dạng `{name, description, inputSchema}`;
- khi gọi tool, arguments do AI sinh ra được merge với context server-side trước khi vào event handler;
- result hiểu các trường `content[].text`, `structuredContent`, `isError`, `metadata`.

### 3.2. Tool aggregation trong socket zone

`SocketPluginEzyAIServerReadyController` không chỉ lấy tool của EzyAI. Nó quét tất cả plugin contexts và app contexts trong zone, lấy `SocketEventHandlerManager` của từng module, rồi nạp vào `SocketEzyAIMcpEventHandlerProvider`.

Ý nghĩa rất quan trọng cho plugin `ezyagent` tương lai:

- Một plugin nghiệp vụ có thể expose tool cho agent chỉ bằng cách đăng ký event handler đúng convention.
- Không cần sửa EzyAI.
- Có thể phân quyền tool theo skill vì AI chỉ nhìn thấy tool nằm trong allowed-tool union của các skill gắn vào profile.

### 3.3. Ranh giới an toàn hiện có

✅ Có sẵn:

- per-skill allowed tools;
- topic guard;
- max tool interactions;
- API key không nằm trong source/config công khai;
- metadata answer có thể trace nguồn/tool;
- server merge context vào tool call.

❗ Chưa đủ cho enterprise agent workspace nếu không bổ sung:

- chưa có approval gate cho tool nhạy cảm;
- chưa có audit/outbox chuẩn cho mọi tool mutation;
- chưa có policy per-agent/per-company/per-space;
- chưa có tool risk classification và confirmation flow trong channel;
- chưa có cơ chế chống prompt injection ngoài topic guard/skill prompt.

---

## 4. Persistence model — không nên duplicate

### 4.1. EzyAI không có bảng riêng

Corpus đã verify: không có bảng `ezyai_*`. Bytecode/tài liệu xác nhận state được tái sử dụng như sau:

- Profile AI là entity `ChatProfile` của EzyChat.
- API key lưu trong platform setting kiểu `PASSWORD`, tên dạng `ezyai_[service]_profile_[profileId]_api_key`; giá trị được mã hóa bởi platform.
- Metadata profile lưu trong `data_meta` với `dataType=chat_profile`.
- Skill là post type `AI_SKILL`; content là system prompt.
- Allowed tools là post metadata `ai_skill_allowed_tool`.
- Quan hệ profile-skill lưu qua metadata `skill_id`.

Kết luận kiến trúc: `ezyagent` chỉ nên lưu **reference** tới service/profile/skill/tool, không copy API key, không duplicate AI profile, không tự viết credential vault.

### 4.2. EzyChat schema

Corpus verify EzyChat là plugin rất mature:

- channel/message/member/profile/poll/reminder/reaction/presence/webhook;
- polymorphic member `member_type/member_id`;
- webhook token lưu hash;
- support profile/member staffing;
- MLS-shaped E2EE tables.

Điểm polymorphic member là nền tảng tốt nếu muốn agent trở thành member first-class. Tuy nhiên hiện bot vẫn được materialize như một user hệ thống `chat-bot`, không phải entity agent riêng.

---

## 5. Realtime/socket và widget

### 5.1. Socket flow

Tài liệu chính thức và bytecode xác nhận flow:

1. Browser lấy socket access token từ backend.
2. Connect WebSocket tới zone `chat`.
3. Login bằng access token.
4. Access app `ezychat`.
5. Gửi command `message` với `channelId`, `message`, `repliedMessageId`, media/links/thread fields.
6. Server lấy identity từ socket session, không tin `senderId` client gửi.
7. Server validate membership/channel lock, lưu message, update last-message/unread/status.
8. Server push message chuẩn hóa tới members.
9. Nếu channel bật chatbot, trigger AI answer.
10. Bot typing/answer được push qua command `botTyping`/message.

Command `chatBot` tồn tại để bật/tắt bot trong channel. Bytecode `SocketChatBotController` xác nhận nó validate channel membership trước khi phát trạng thái mới tới members.

### 5.2. Embed widget

Artifact `embed.js` của EzyChat 0.4.1 cho thấy:

- host chỉ cần script có `data-profile=<embedKey>`;
- script tự tạo iframe tới `/ezychat/widget?profile=<embedKey>`;
- origin được derive từ script URL;
- widget mặc định fixed `380x600`, max viewport;
- fullscreen được điều khiển qua `postMessage` type `ezychat-fullscreen`, có kiểm tra `event.origin` và `event.source`.

Đây là surface nhúng rất phù hợp cho customer support. Với internal agent workspace, nên dùng socket/API trực tiếp thay vì chỉ embed iframe nếu cần UX agent-native.

### 5.3. Operational trap

Socket lane phải được start với classpath đầy đủ gồm mọi `socket/plugins/<name>/lib/*` và `socket/apps/<name>/lib/*`. Nếu không, websocket có thể connect nhưng plugin/app không load đúng; login/push/tool registration fail hoặc im lặng. Đây là trap đã xác nhận trong môi trường local/dev.

---

## 6. Human handoff hiện có

Tài liệu chính thức mô tả handoff là **manual**, không phải agent escalation tự động:

1. AI trả lời ban đầu.
2. Nhân viên vào EzyChat → Trò chuyện.
3. Nhân viên đọc lại lịch sử AI.
4. Nhân viên tắt switch `Chat bot` trong conversation.
5. Nhân viên trả lời trực tiếp; khách không phải bắt đầu lại cuộc trò chuyện.

Điều này tốt cho support widget, nhưng chưa đủ cho “agent chat” trong workspace:

- chưa có intent-based escalation;
- chưa có assignment queue/SLA;
- chưa có confidence threshold;
- chưa có approval cards trong channel;
- chưa có agent handoff ngược lại từ human về bot theo policy.

---

## 7. Khác biệt EzyChat 0.3.9 → 0.4.1

Artifact diff trong nghiên cứu này:

- ✅ Không có class mới/xóa trong `ezychat-sdk`: 439 classes cả hai version.
- ✅ Chỉ 3 class SDK thay đổi byte-level, chủ yếu quanh `ChatMessageResourceRepository/Service`.
- ✅ Migration mới `alter-ezychat-tables-7.sql`:
  - thêm index `index_resource_type_id_status_channel` trên `ezychat_chat_message_resources`;
  - chuyển media đính kèm trong message từ `ADDED` sang `PROTECTED` khi owner khớp sender;
  - chuyển media của E2EE files sang `PROTECTED`.
- ✅ `chat-message-resources.sql` cũng thêm index tương ứng cho fresh install.

Ý nghĩa: 0.4.1 là hardening/performance release cho media/file access, không phải thay đổi lớn về agent chat. Các deep-dive 0.3.9 vẫn dùng được cho cơ chế agent, nhưng media visibility trong chat nên đọc theo 0.4.1.

---

## 8. Security/privacy assessment

### Điểm mạnh

- ✅ Identity socket lấy từ access token/session, không tin client-supplied sender.
- ✅ Membership được validate trước khi gửi socket message/change chatbot state.
- ✅ Bot không tự trả lời chính nó; staff/admin không trigger bot.
- ✅ Reply quota per user tồn tại.
- ✅ API key provider lưu setting `PASSWORD` và hỗ trợ masked update.
- ✅ Webhook token hash at rest.
- ✅ Media chat/E2EE files được chuyển `PROTECTED` trong 0.4.1.
- ✅ Tool whitelisting per skill là ranh giới agentic rõ.

### Rủi ro/câu hỏi còn mở

- ❓ E2EE + AI: nếu channel bật E2EE thật, server/bot có đọc được plaintext không? Về nguyên tắc E2EE không nên cho server đọc; cần verify có cơ chế bot-device/key sharing hay bot chỉ hoạt động ở non-E2EE channels.
- ❓ Prompt injection từ knowledge/tool output chưa có lớp sanitization/policy độc lập.
- ❓ Tool arguments do AI sinh ra có thể nguy hiểm nếu tool mutation không tự enforce authorization; allowed-tool chỉ là gate cấp skill, không thay thế authorization domain.
- ❓ Không có approval gate mutation và audit/outbox chuẩn cho action agent.
- ❓ Credential rotation/re-encryption của EzyAI chưa được verify riêng.
- ❓ Live provider behavior chưa verify vì cần API key thật.
- ❓ Socket end-to-end agent flow chưa được verify trên runtime trong nghiên cứu này.

---

## 9. Fit với định hướng plugin `ezyagent`

### Nên reuse trực tiếp

| Khả năng | Reuse từ | Không nên làm lại |
|---|---|---|
| Channel/message/member/presence/history | EzyChat | Không clone schema chat |
| Widget/support/basic socket transport | EzyChat | Không viết lại websocket protocol |
| Provider API keys/profiles/models/streaming | EzyAI | Không lưu key riêng |
| Skill prompts + tool whitelist | EzyAI | Không tạo prompt-store song song |
| MCP-style tool discovery/invocation | EzyAI + socket events | Không hard-code tool vào agent core |
| Knowledge search posts/products | EzyAI knowledge | Không duplicate basic chunking/search |

### Phần `ezyagent` nên sở hữu

1. **Agent registry**: agent là entity first-class với id, display name, persona, status, owner, company/space scope, capabilities.
2. **Agent-member binding**: map agent ↔ channel member/chat profile/service profile; hỗ trợ nhiều agents trong cùng workspace.
3. **Policy engine**: agent được phép đọc/gửi/gọi tool gì theo org/company/space/object/share.
4. **Approval gates**: mutation nhạy cảm phải tạo approval card trong channel; human approve/reject trước khi execute.
5. **Audit/outbox**: mọi tool mutation có durable intent, executor, approval, result, rollback/reference.
6. **Delegation/orchestration**: router agent chọn specialist agent; handoff rõ ràng giữa AI/human/agent khác.
7. **Tool mediation layer**: tool events nghiệp vụ không được gọi trực tiếp bởi model; đi qua authorization + risk classification + approval policy.
8. **Agent memory** có kiểm soát: tách conversation context ngắn hạn khỏi memory dài hạn; retention/tenant scoping rõ.

### Kiến trúc đề xuất

```text
EzyChat channels/messages
        |
        v
ezyagent inbox/orchestrator
        |
        +--> Agent registry + membership binding
        +--> Policy/authorization
        +--> EzyAI ChatBotServiceManager / profiles / skills
        +--> Tool mediation
                  |
                  +--> safe read tools
                  +--> guarded write tools -> approval gate -> outbox
        +--> audit/event log
```

Nguyên tắc: EzyChat là transcript + transport, EzyAI là model/tool runtime, `ezyagent` là governance + orchestration.

---

## 10. Lộ trình xây dựng tối thiểu

### Phase 1 — Chứng minh reuse

- Cài EzyChat + EzyAI + dependencies đúng thứ tự.
- Start socket lane với full module classpath.
- Tạo provider profile test bằng API key thật hoặc mock OpenAI-compatible endpoint.
- Verify: socket login, channel create, bot member, streaming answer, persisted answer, skill whitelist.

### Phase 2 — Agent MVP

- Thêm agent registry và binding agent↔chat profile.
- Cho phép nhiều agent persona, nhưng vẫn invoke qua EzyAI profiles.
- Expose một vài read-only MCP tools từ plugin nghiệp vụ.
- Hiển thị nguồn/metadata tool trong message UI.

### Phase 3 — Enterprise safety

- Tool risk classification: read/write/destructive/external-money-moving.
- Approval cards trong channel cho mutation.
- Audit/outbox durable.
- Policy per company/space/object share.
- Red-team prompt injection và tool abuse.

### Phase 4 — Advanced orchestration

- Router/specialist agents.
- Human handoff tự động theo confidence/intent/SLA.
- Agent memory dài hạn có retention policy.
- E2EE-compatible design decision: bot không đọc plaintext hoặc channel explicitly opt-in cho server-visible AI.

---

## 11. Open questions cần verify trước khi cam kết thiết kế

1. E2EE channels có thể dùng chatbot không, và nếu có thì plaintext/key sharing hoạt động thế nào?
2. ~~Socket lane của EzyChat/EzyAI trên core 1.6.3 có hoạt động end-to-end không khi start đúng classpath?~~ **ĐÃ VERIFY ✅ — xem phần 11A.**
3. Một channel có thể có nhiều bot/agent identities song song không, hay hiện tại chỉ giả định một `chat-bot` user?
4. MCP tool event từ plugin custom có được aggregate đúng trong cùng zone không khi plugin là socket-app vs socket-plugin?
5. Topic guard và skill whitelist có đủ mạnh trước prompt injection thực tế không?
6. API key profile rotation/re-encryption đi theo cơ chế nào khi đổi platform encryption key?
7. Có rate limit/cost guard per profile/company ngoài reply quota per user không?

---

## 11A. Live verification trên sandbox isolated — 2026-12-07

**Status: DONE_WITH_CONCERNS.** Luồng agent chat chính đã chạy end-to-end thật trên sandbox compose một sandbox compose project riêng, core `1.6.3`, với provider là mock OpenAI-compatible chạy local. Không dùng API key provider thật.

### 11A.1. Phạm vi đã dựng

- ✅ Core `1.6.3` + EzyArticle `1.5.8` chạy Admin `127.0.0.1:19090`, Web `127.0.0.1:18080`.
- ✅ Đã cài dependency closure thật qua installer: `ezyai 0.2.0`, `ezychat 0.4.1`, `graphql 0.3.3`, `ezyarticle 1.5.8`, `ecommerce 1.6.0`; sau đó cài thêm `ezylogin 0.4.9` và `ezymail 0.3.4`.
- ✅ Admin bootstrap hoàn toàn programmatic qua `/setup-admin` + `POST /api/v1/login`; token không được ghi vào báo cáo.
- ✅ `/management/apis` trả `200 application/json`; đếm được 70 route `/ezychat/api/v1`, 37 route `/ezyai/api/v1`, 43 route `/ezylogin/api/v1` trên admin lane.
- ✅ Database có 26 bảng `ezychat_*`, 0 bảng `ezyai_*` — xác nhận lại nhận định EzyAI dùng chung persistence của EzyChat/core.

### 11A.2. Socket lane

Compose service **không tự start socket**; phải start thủ công trong container. Lần start đúng dùng classpath chứa đủ `lib/*` của mọi socket plugin/app:

```text
socket/plugins/ecommerce/lib/*
socket/plugins/ezyai/lib/*
socket/plugins/ezyarticle/lib/*
socket/plugins/ezychat/lib/*
socket/plugins/graphql/lib/*
socket/plugins/socket-monitor/lib/*
socket/apps/ezychat/lib/*
```

Evidence log console:

- ✅ `zone: chat added plugin: ecommerce/ezyai/ezyarticle/ezychat/graphql`
- ✅ `zone: chat added app: ezychat`
- ✅ `start plugins: [ezychat, ezyai, ecommerce, graphql, ezyarticle]`
- ✅ `start apps: [ezychat]`
- ✅ `SocketPluginEzyAIServerReadyController` xuất hiện trong startup log
- ✅ websocket/management connector listen trên `0.0.0.0:2208`
- ✅ `socket server start successfully`

Vì compose không publish port `2208`, verification dùng TCP proxy local `127.0.0.1:2208 -> container:2208`.

### 11A.3. Cấu hình cần thiết để widget guest chat chạy

Hai blocker cấu hình thật xuất hiện:

1. `ezyChatViaSocketOnWeb` ban đầu là `false` vì profile do EzyAI tạo có `chat_transport_type NULL`. Sau khi cập nhật EzyChat profile qua admin API với `chatViaSocketOnWeb=true`, DB chuyển `chat_transport_type=SOCKET` và widget render `ezyChatViaSocketOnWeb: true` + load `ezyclient-1.0.5.js`.
2. Guest flow ban đầu bị `403` tại `POST /ezylogin/api/v1/open-register`. Sau khi bật các setting sandbox `ezylogin_allow_open_user_register`, `ezylogin_allow_user_register`, `ezylogin_allow_user_login`, `ezylogin_allow_user_get_socket_access_token`, cùng payload open-register trả `200` và có `socketAccessToken` trong response. Việc bật setting trong verification này được thực hiện trực tiếp trên sandbox DB; chưa verify đường cập nhật qua admin UI/API.

### 11A.4. End-to-end realtime agent chat — PASS ✅

Luồng browser thật bằng Playwright/CDP trên widget `/ezychat/widget?profile=<embedKey>`:

1. Widget gọi `POST /ezylogin/api/v1/open-register` → `200`.
2. Browser mở `ws://localhost:2208/ws`.
3. Handshake socket thành công.
4. Login socket bằng access token thành công: server trả `socketUserType=USER` và `socketUserUuid`.
5. `APP_ACCESS ["ezychat"]` → server trả `[2,"ezychat",[]]`.
6. Widget gọi `POST /ezychat/api/v1/support/channels/add?profile=<embedKey>` → `200`, tạo channel `1`.
7. Browser gửi socket command `message` với `channelId:1`, `message:"ping agent verification"`.
8. Server push lại message user qua socket với `type:"NORMAL"`, `contentType:"TEXT"`.
9. Server push `botTyping` rồi push final bot message qua socket.
10. UI hiển thị cả câu hỏi và câu trả lời `MOCK_AI_ANSWER: ping agent verification`.
11. Mock provider nhận đúng 1 request `POST /v1/chat/completions`, có Authorization header, `stream:true`, `model:"mock-gpt"`.

Payload provider mock ghi nhận:

```json
{
  "model": "mock-gpt",
  "stream": true,
  "stream_options": "...present...",
  "max_completion_tokens": 256,
  "messages": [
    {"role":"system","content":"You are a verifier"},
    {"role":"user","content":"ping agent verification"}
  ]
}
```

Evidence excerpts: [ezyagent-chat-verification-evidence.md](ezyagent-chat-verification-evidence.md#happy-path-provider-and-widget-evidence). Screenshot và trace đầy đủ vẫn là artifact local của sandbox, không đưa vào public repo; access token/credential không xuất hiện trong tài liệu này.

### 11A.5. Persistence và identity sau khi chat

DB evidence:

```text
ezychat_channels:
id=1 channel_type=SUPPORT visibility=PRIVATE conversation_type=DIRECT
channel_format=CHANNEL creator_type=USER creator_id=3
status=ACTIVATED encryption_mode=NONE

message 1:
sender_type=USER sender_id=3 message_type=NORMAL
content_type=TEXT message="ping agent verification"

message 2:
sender_type=USER sender_id=1 message_type=CHAT_BOT
content_type=JSON
message={"contentType":"MARKDOWN","content":"MOCK_AI_ANSWER: ping agent verification","metadata":{}}
```

Xác nhận quan trọng cho agent workspace: bot answer **không có member type riêng**; bot vẫn là `sender_type=USER` với `sender_id=1` và display name `Chat Bot`. Điều này củng cố kết luận bot hiện tại là một system user, chưa phải agent first-class riêng.

API key của profile được lưu ở setting `ezyai_chatgpt_profile_1_api_key` với `data_type=PASSWORD`, không thấy plaintext trong DB. Báo cáo chỉ ghi metadata này, không ghi giá trị.

### 11A.6. Concerns mới phát hiện trong verification

1. **Admin test-chat endpoint có dấu hiệu contract mismatch.** Request theo payload UI (`profileName`, `model`, `messages`) trả `200 text/event-stream` nhưng body rỗng; log admin có `NullPointerException` trong error writer của `AdminAIChatControllerService`. Request thử theo shape SDK (`profile`, `contextMessages`) trả `400 {"fields":"invalid"}`. Cần tách một verification riêng trước khi kết luận bug, nhưng không nên coi admin test-chat endpoint là đã verify.
2. **Socket lane vẫn là operational manual step.** Compose không start/publish socket; classpath thiếu module là failure mode nguy hiểm vì websocket vẫn có thể listen nhưng login/app behavior không đầy đủ.
3. **Guest chat phụ thuộc EzyLogin settings.** Nếu open-register không bật, widget chỉ báo lỗi server chung và không vào được socket flow.
4. Verification dùng mock provider nên đã chứng minh integration path EzyChat→EzyAI→OpenAI-compatible client→SSE/persistence, nhưng **chưa chứng minh provider thật** (auth thật, model thật, rate limits, tool schema của provider thật).
5. E2EE chưa verify: channel test có `encryption_mode=NONE`.

### 11A.7. Kết luận sau live verification

Câu trả lời thực nghiệm quan trọng nhất: **EzyChat + EzyAI có thể chạy agent chat realtime end-to-end trên core 1.6.3** khi cấu hình đúng. Đây là nền đủ mạnh để reuse cho agent workspace. Tuy vậy, operational setup và một số contract cấu hình còn fragile; và các yêu cầu enterprise-agent của agent workspace (multi-agent identity, approval gate, audit/outbox, policy theo company/space/object) vẫn phải nằm ở plugin `ezyagent` phía trên.


---

## 11B. Extended verification — negative cases, tool loop, multi-agent boundary

**Status: DONE_WITH_CONCERNS.** Phần này bổ sung sau vòng verification happy-path ban đầu. Kết luận happy path vẫn đúng, nhưng các kiểm tra mở rộng cho thấy nền hiện tại **dùng được cho single-agent chatbot**, còn **chưa đủ làm nền multi-agent enterprise** nếu không có plugin `ezyagent` phía trên.

### 11B.1. Verification matrix

| Hạng mục | Kết quả | Evidence ngắn |
|---|---|---|
| Happy path socket + AI answer | ✅ PASS | widget → open-register → websocket login/app access → channel → message → botTyping/final answer → DB |
| Invalid socket access token | ✅ PASS | server trả `[21,[4,"invalid token"]]` rồi đóng kết nối |
| Gửi message khi chưa login/app access | ✅ PASS | không nhận message; kết nối đóng, không có leak/persist |
| Non-member gửi vào channel người khác | ✅ PASS | server trả `err [404,"channelNotFound"]`; không persist |
| Missing channel | ✅ PASS | cùng lỗi `channelNotFound` |
| AI provider call path | ✅ PASS với mock | request đúng `/v1/chat/completions`, `stream:true`, system+user messages, max tokens |
| Skill-scoped tool whitelist | ✅ PASS | provider request chỉ expose đúng 1 tool được allow |
| MCP-style tool execution loop | ✅ PASS cho built-in knowledge tool | provider call 1 trả `tool_calls`; EzyAI execute tool; provider call 2 chứa `assistant` + `tool` result; final answer persist |
| Custom MCP event aggregation | ❓ chưa live-verify | mới có bytecode evidence, chưa viết plugin custom để test |
| Multi-profile persona | ✅ có giới hạn | từng channel bind profile riêng và gọi đúng model/system prompt |
| Multi-agent first-class identity | ❌ chưa có | mọi bot answer vẫn cùng `sender_type=USER sender_id=1`, display `Chat Bot` |
| Admin test-chat endpoint | ❌ FAIL/bug | payload UI đúng contract vẫn không gọi provider; SSE `200` body rỗng |
| E2EE + AI | ❓ chưa live-verify; ⚠️ thiết kế rủi ro | bytecode cho thấy MLS bắt buộc ciphertext, còn chatbot đọc ciphertext như context |
| Provider thật | ❓ chưa verify | chưa có credential thật; mới verify OpenAI-compatible contract bằng mock |
| Cost/rate guard company/profile | ❌ chưa thấy | bytecode chỉ xác nhận reply quota per user |

### 11B.2. Socket negative/authorization probes

Evidence excerpts: [ezyagent-chat-verification-evidence.md](ezyagent-chat-verification-evidence.md#socket-negativeauthorization-probes).

- Invalid token: sau handshake, login bằng token giả nhận response `[21,[4,"invalid token"]]`; connection close.
- Gửi command `message` trước login/app access: không có message response, không tạo DB row; connection close.
- User hợp lệ nhưng không phải member của channel `1`: gửi message nhận `err [404,"channelNotFound"]`.
- Channel không tồn tại `999999`: cùng `err [404,"channelNotFound"]`.

Kết luận: basic socket authorization/member boundary hoạt động đúng ở mức tối thiểu. Chưa test admin/staff privilege matrix, muted/locked channel, spam/archived channel.

### 11B.3. Multi-agent/profile boundary

Đã tạo profile thứ hai `mock-openai-2` với model `mock-gpt-2`, system prompt `You are agent two`, bật socket transport và chạy widget bằng embed key riêng.

Evidence:

- Channel `1` bind `chat_profile_id=1`; channel `2` bind `chat_profile_id=2`.
- Request provider của channel 2 đúng `model=mock-gpt-2` và system `You are agent two`.
- Bot vẫn trả lời và persist đúng.

Nhưng DB cho cả hai channel đều có bot answer:

```text
sender_type=USER
sender_id=1
senderDisplayName=Chat Bot
message_type=CHAT_BOT
```

Kết luận: EzyChat/EzyAI hỗ trợ **nhiều profile/persona theo channel**, nhưng không hỗ trợ **nhiều agent identity first-class**. Không có agent member type riêng, không có per-agent sender id, không có cơ chế rõ ràng để nhiều agent cùng ngồi trong một channel và được mention/route riêng.

Concern phụ: trong quá trình cấu hình, `PUT /ezychat/api/v1/chat-profiles/{id}` theo payload form hiện tại làm cột `name` của cả hai profile thành `NULL`. Đây là operational bug/fragility cần verify và tách issue riêng; embed key vẫn hoạt động vì channel bind theo id.

### 11B.4. Skill-scoped MCP/tool loop

Đã tạo skill `Knowledge Probe Skill` (`PUBLISHED`), allow đúng một tool `search_knowledge_data_list`, rồi gắn skill vào profile 2.

Mock provider được điều khiển để trả OpenAI-style `tool_calls` cho tool đó. Kết quả:

1. Provider request đầu tiên chứa đúng **1 tool schema** là `search_knowledge_data_list`; tool built-in còn lại không xuất hiện vì không được allow.
2. EzyAI đọc `tool_calls`, execute tool thật trong platform.
3. Provider request thứ hai chứa message roles `system,user,assistant,tool`.
4. Final answer từ provider được đưa về widget và persist.

Ban đầu profile có `dataSource` rỗng nên tool result là:

```text
Error: knowledge data source not found
```

Sau khi đổi `dataSource=DEFAULT`, tool result đổi thành:

```text
No article found.
{"dataList":[]}
```

Điều này chứng minh built-in knowledge tool thật sự được execute tới datasource layer; sandbox chưa có article nên kết quả rỗng. Đây cũng là operational trap: `dataSource` rỗng không phải default an toàn mà làm tool fail.

Giới hạn còn lại: chưa live-verify custom `*_mcp_tool_event` từ plugin nghiệp vụ, chưa test tool mutation/approval, chưa red-team prompt injection.

### 11B.5. Admin test-chat endpoint là bug thật, không chỉ là payload sai

Evidence excerpts: [ezyagent-chat-verification-evidence.md](ezyagent-chat-verification-evidence.md#admin-test-chat-contract-analysis).

Bytecode xác nhận controller nhận đúng DTO UI `AdminChatRequest(profileName, model, systemMessage, maxTokens, messages)`. Vì vậy payload UI không sai contract.

Vấn đề nằm ở implementation:

- Controller gọi converter với `profile=null`.
- Converter chỉ copy `systemMessage` + `messages` vào `ChatBotRequestModel`.
- `AbstractAIChatService.createInputStream` ngay đầu gọi `request.getProfile().getId()` để resolve API key.
- Kết quả là NullPointerException trước khi provider được gọi.
- Error writer cũng NPE, nên client nhận `200 text/event-stream` với body rỗng — failure bị che giấu.

Kết luận: admin test-chat của EzyAI `0.2.0` là broken path theo evidence bytecode + live probe. Nên tách thành upstream issue riêng nếu cần.

### 11B.6. E2EE + AI: chưa live-verify nhưng đã có risk signal mạnh

Bytecode `SocketMessageValidator.validateEncryption` cho thấy khi channel là MLS:

- plaintext non-encrypted message bị reject;
- message phải là `contentType=ENCRYPTED`;
- payload phải là JSON có `epoch`, `deviceId`, `ciphertext`;
- epoch/device phải hợp lệ và device phải thuộc đúng sender.

Trong khi đó `ChatBotAnswerService` không thấy kiểm tra encryption mode/content type trước khi lấy recent messages làm context. Suy ra theo bytecode: bot sẽ được trigger và đưa ciphertext/encrypted JSON vào context thay vì plaintext.

Kết luận thận trọng:

- Chưa có evidence cho thấy server/bot giữ key để đọc plaintext MLS.
- Rủi ro chính không phải plaintext leak, mà là AI được gọi với ciphertext vô nghĩa → cost/noise và UX sai.
- Vẫn cần live-verify bằng MLS group/device thật trước khi khẳng định behavior cuối cùng.
- Với agent workspace, E2EE nên là explicit opt-in: hoặc AI không tham gia kênh E2EE, hoặc client-side plaintext mediation rõ ràng, không nên mặc định server-readable.

### 11B.7. Quota/security limits hiện biết

- `ChatBotReplyQuotaService.allowReply(senderId)` xác nhận quota theo user.
- Chưa thấy cost/rate guard theo company/tenant/profile/model.
- Tool execution hiện chỉ bị skill whitelist + max interactions; chưa có risk classification, approval gate, audit/outbox.
- Vì MCP tools là code trong cùng zone, một tool mutation nếu được expose là có thể chạy trực tiếp; đây là lý do `ezyagent` cần mediation layer.

### 11B.8. Kết luận cập nhật sau extended verification

Nền EzyChat + EzyAI **đáng reuse** cho agent workspace ở các lớp:

- conversation/channel/message persistence;
- realtime socket transport;
- provider abstraction;
- profile/system prompt;
- skill-scoped tool whitelist;
- non-stream tool loop và final streaming/persistence.

Nhưng hiện tại chỉ nên xem là **single-bot AI chat substrate**, chưa phải agent platform enterprise. Các khuyếm khuyết structural rõ hơn sau verify:

1. một bot system user duy nhất, không có first-class agent identity;
2. chưa có multi-agent routing/mention/delegation trong cùng channel;
3. chưa có approval/audit/outbox cho tool mutation;
4. operational config dễ gãy: socket classpath manual, profile socket flag, open-register settings, datasource rỗng;
5. admin test-chat endpoint broken và che lỗi;
6. E2EE + AI chưa có design behavior an toàn;
7. chưa verify provider thật và custom MCP plugin.

Do đó recommendation không đổi nhưng mạnh hơn: `ezyagent` phải là governance/orchestration layer, và trước khi build xa cần một nhóm verification riêng cho custom MCP tools + multi-agent UX + E2EE.

---

## 12. Sources đã dùng

- Corpus deep-dives: `docs/plugins/ezychat.md`, `docs/plugins/ezyai.md`.
- Official mirrored docs: `docs/plugins/official/ezychat/09-huong-dan-tich-hop-chat-bot-cho-ezychat.md`, `docs/plugins/official/ezyai/01-tong-quan-plugin-ezyai.md`, `03-huong-dan-tao-mot-chat-profile-voi-ezyai.md`, `05-mo-ta-tinh-nang-cai-dat-cua-ezyai.md`, `06-huong-dan-cai-dat-lop-mo-rong-danh-sach-dich-vu-ai-cho-ezyai.md`.
- Runtime/verification matrix: `docs/verification/ezyplatform-1.6.3-runtime-runbook.md`, `docs/verification/ezyplatform-1.6.3-deep-dive.md`.
- Artifact inspection: marketplace ZIPs `ezychat-0.3.9`, `ezychat-0.4.1`, `ezyai-0.2.0` downloaded with `platformVersion=1.6.3`, inspected by zip diff, SQL diff and `javap`.
- Official blog workflow: chatbot setup and AI-to-human support handoff chapters.
