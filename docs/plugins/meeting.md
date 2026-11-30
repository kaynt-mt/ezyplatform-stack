# meeting

Online meetings, rooms, participants, invitations, notes, and transcripts over LiveKit or Jitsi.

- **Marketplace version on core 1.6.1:** `0.0.1`.
- **Verified modules:** `admin-plugin`, `web-plugin`.
- **Installation:** Passed on core 1.6.1. See the environment and general limitations in the [test report](test-report.md).

## Module map

| Lane / directory | Declared package | Declared runtime dependencies |
|---|---|---|
| `admin-plugin` — `admin/plugins/meeting` | `org.youngmonkeys.meeting` | [ecommerce](ecommerce.md), [ezychat](ezychat.md) |
| `web-plugin` — `web/plugins/meeting` | `org.youngmonkeys.meeting` | [ezyaccount](ezyaccount.md), [ezychat](ezychat.md), [ezylogin](ezylogin.md) |

## HTTP, UI, and resources

The paths below come from annotations in the JAR. Mount prefixes and access permissions may differ by lane; the URLs that were actually called are listed in the testing section.

**admin-plugin** — 68 method/URI combinations identified; representative sample:

| Annotation HTTP | Class |
|---|---|
| `GET /meetings` | `AdminMeetingsController` |
| `GET /create-meeting` | `AdminMeetingsController` |
| `GET /meetings/{meetingId}` | `AdminMeetingsController` |
| `GET /m/{roomName}` | `AdminMeetingsController` |
| `GET /meeting-rooms` | `AdminMeetingRoomsController` |
| `GET /meeting-providers` | `AdminMeetingProvidersController` |
| `GET /settings` | `AdminSettingsController` |
| `GET /api/v1/meetings` | `AdminApiMeetingController` |
| `POST /api/v1/meetings/add` | `AdminApiMeetingController` |
| `POST /api/v1/meetings/{meetingId}/join` | `AdminApiMeetingController` |
| `POST /api/v1/meetings/{meetingId}/end` | `AdminApiMeetingController` |
| `PUT /api/v1/meetings/{meetingId}/lock` | `AdminApiMeetingController` |
| `POST /api/v1/meetings/{meetingId}/participants/{participantId}/ban` | `AdminApiMeetingController` |
| `PUT /api/v1/meeting-providers/{code}/activate` | `AdminApiMeetingProviderController` |
| `POST /api/v1/meeting-rooms/add` | `AdminApiMeetingRoomController` |
| `GET /api/v1/meeting/livekit-server` | `AdminApiLiveKitServerController` |
| `POST /api/v1/meeting/livekit-server/install` | `AdminApiLiveKitServerController` |
| `GET /api/v1/meeting-providers/{code}/jitsi-docker-setup` | `AdminApiJitsiDockerController` |
| `PUT /api/v1/settings` | `AdminApiSettingController` |

**web-plugin** — 31 method/URI combinations identified; representative sample:

| Annotation HTTP | Class |
|---|---|
| `GET /meeting/m/{roomName}` | `WebMeetingRoomController` |
| `GET /account/meetings` | `WebAccountMeetingController` |
| `GET /account/meetings/{roomName}` | `WebAccountMeetingController` |
| `GET /api/v1/meeting/my-meetings` | `WebMeetingApiController` |
| `POST /api/v1/meeting/meetings/add` | `WebMeetingApiController` |
| `GET /api/v1/meeting/meetings/{roomName}` | `WebMeetingApiController` |
| `POST /api/v1/meeting/meetings/{roomName}/join` | `WebMeetingApiController` |
| `POST /api/v1/meeting/meetings/{roomName}/leave` | `WebMeetingApiController` |
| `POST /api/v1/meeting/meetings/{roomName}/end` | `WebMeetingApiController` |
| `POST /api/v1/meeting/meetings/{roomName}/participants/{participantId}/admit` | `WebMeetingApiController` |
| `POST /api/v1/meeting/meetings/{roomName}/invitations/add` | `WebMeetingApiController` |
| `POST /api/v1/meeting/meetings/{roomName}/guests/register` | `WebMeetingGuestApiController` |
| `GET /api/v1/meeting/meetings/{roomName}/chat/messages` | `WebMeetingRoomApiController` |
| `GET /api/v1/meeting/meetings/{roomName}/notes` | `WebMeetingRoomApiController` |
| `GET /api/v1/meeting/meetings/{roomName}/transcript-segments` | `WebMeetingRoomApiController` |
| `GET /api/v1/meeting/virtual-backgrounds` | `WebMeetingVirtualBackgroundApiController` |

- **admin-plugin – Menus (final keys and paths in menus.properties):** `meeting: /`, `create_meeting: /create-meeting`, `meetings: /meetings`, `meetings_details: ~/meetings/{meetingId}`, `meetings_room: ~/m/{roomName}`, `meeting_rooms: /meeting-rooms` (+7).

- **admin-plugin – Template:** `meeting/meeting-provider/jitsi/details.html`, `meeting/meeting-provider/jitsi/docker-setup.html`, `meeting/meeting-provider/list.html`, `meeting/meeting-provider/livekit/details.html`, `meeting/meeting-room/add.html`, `meeting/meeting-room/list.html`, `meeting/meeting/chat.html` (+19).

- **admin-plugin – Static resources:** `meeting/css/style.css`, `meeting/js/admin-profile.js`, `meeting/js/livekit-client.umd.min.js`, `meeting/js/livekit-track-processors.min.js` (+6).

- **web-plugin – Template:** `meeting/fragments/room.html`, `meeting/guest-join.html`, `meeting/meeting-provider/jitsi/room.html`, `meeting/meeting-provider/livekit/room.html`, `meeting/meeting-provider/livekit/virtual-background.html`, `meeting/my-meeting-details.html`, `meeting/my-meetings.html` (+8).

- **web-plugin – Static resources:** `meeting/js/livekit-client.umd.min.js`, `meeting/js/livekit-track-processors.min.js`, `meeting/mediapipe/selfie_segmenter.tflite`, `meeting/mediapipe/vision_wasm_internal.wasm` (+3).

## Data and migrations

- **Table in the DDL packaging (8):** `meeting_meeting_invitations`, `meeting_meeting_notes`, `meeting_meeting_participants`, `meeting_meeting_transcript_segments`, `meeting_meetings`, `meeting_provider_settings`, `meeting_rooms`, `meeting_virtual_backgrounds`.
- **SQL admin-plugin (1 file):** `resources/scripts/scripts.sql`.

## JARs, configuration, and extension points

### admin-plugin

- **JARs inspected:** `meeting-admin-plugin-0.0.1.jar`, `meeting-sdk-0.0.1.jar`; 280 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.youngmonkeys.meeting.admin.controller.api`, `org.youngmonkeys.meeting.admin.controller.view`, `org.youngmonkeys.meeting.provider.livekit` (+25).
- **Controllers, services, and repositories (sample):** `AdminApiJitsiDockerController`, `AdminApiLiveKitRoomController`, `AdminApiLiveKitServerController`, `AdminApiMeetingController`, `AdminApiMeetingProviderController`, `AdminApiMeetingRoomController`, `AdminApiMeetingVirtualBackgroundController`, `AdminMeetingControllerService`, `AdminMeetingProviderControllerService`.
- **Configuration and permission classes (sample):** `AdminMeetingApplicationReadyConfig`, `MeetingProviderConfig`, `MeetingProviderSetting`, `MeetingRole`.

### web-plugin

- **JARs inspected:** `meeting-sdk-0.0.1.jar`, `meeting-web-plugin-0.0.1.jar`; 243 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.youngmonkeys.meeting.provider.jitsi`, `org.youngmonkeys.meeting.provider.livekit`, `org.youngmonkeys.meeting.web.controller.api` (+20).
- **Controllers, services, and repositories (sample):** `JitsiMeetingProviderService`, `LiveKitMeetingProviderService`, `MeetingInvitationRepository`, `MeetingParticipantService`, `MeetingRepository`, `MeetingRoomService`, `MeetingTranscriptSegmentService`, `WebMeetingApiController`, `WebMeetingRoomApiController`.
- **Configuration and permission classes (sample):** `MeetingProviderConfig`, `MeetingProviderSetting`, `MeetingRole`.

Classes and resources show that extension points are packaged; they do not establish API stability or confirm that every handler path has run.

## Sandbox observations

Runtime-verified on core **1.6.1** in the isolated QA sandbox: installed via `install-plugins.py --only meeting` together with its transitive dependency closure (`ecommerce`, `ezyaccount`, `ezychat`, `ezylogin`, `ezyarticle`, `ezymail`). All 8 `meeting_*` tables were created in MySQL. Authenticated Admin `/meeting/meetings`, `/meeting/meeting-rooms`, `/meeting/create-meeting`, `/meeting/meeting-providers`, and `/meeting/settings` returned 200, and unauthenticated Web `/meeting/m/testroom` returned 401 (auth-gated). Startup and request logs had no ERROR/WARN lines, stack traces, or Thymeleaf errors. No live LiveKit or Jitsi server was connected, and joining a room as an end user was not exercised.

## Integration notes

Real audio/video requires a LiveKit or Jitsi server: the Admin lane bundles install/start/stop endpoints and a Jitsi Docker setup guide for that purpose. Media assets (LiveKit client JS and MediaPipe segmentation WASM) ship inside the package for in-browser virtual backgrounds. A 200 on the meeting list screens does not prove media connectivity.

[Back to the plugin index](README.md)
