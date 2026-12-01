package com.stackreference.plugin.web.response;

import lombok.AllArgsConstructor;
import lombok.Getter;

@Getter
@AllArgsConstructor
public class WebStackReferenceLeaderboardEntryResponse {
    private final int rank;
    private final String name;
    private final String guild;
    private final int level;
    private final long kills;
    private final long gold;
    private final int avatarHue;
}
