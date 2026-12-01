package com.stackreference.plugin.web.controller.api;

import com.stackreference.plugin.web.response.WebStackReferenceLeaderboardEntryResponse;
import com.stackreference.plugin.web.service.WebStackReferenceLeaderboardService;
import com.tvd12.ezyhttp.server.core.annotation.Api;
import com.tvd12.ezyhttp.server.core.annotation.Controller;
import com.tvd12.ezyhttp.server.core.annotation.DoGet;
import com.tvd12.ezyhttp.server.core.annotation.RequestParam;
import lombok.AllArgsConstructor;

import java.util.List;

@Api
@Controller("/api/v1/stack-reference")
@AllArgsConstructor
public class WebStackReferenceGameApiController {

    private final WebStackReferenceLeaderboardService leaderboardService;

    @DoGet("/leaderboard")
    public List<WebStackReferenceLeaderboardEntryResponse> leaderboardGet(
        @RequestParam(value = "sortBy", defaultValue = "level") String sortBy,
        @RequestParam(value = "limit", defaultValue = "10") int limit
    ) {
        return leaderboardService.getLeaderboard(sortBy, Math.min(limit, 50));
    }
}
