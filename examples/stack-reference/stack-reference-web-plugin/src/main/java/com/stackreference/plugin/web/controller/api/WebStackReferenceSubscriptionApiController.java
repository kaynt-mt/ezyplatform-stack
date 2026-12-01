package com.stackreference.plugin.web.controller.api;

import com.stackreference.plugin.web.request.WebStackReferenceSubscribeRequest;
import com.stackreference.plugin.web.service.WebStackReferenceSubscriptionService;
import com.tvd12.ezyhttp.core.exception.HttpBadRequestException;
import com.tvd12.ezyhttp.core.response.ResponseEntity;
import com.tvd12.ezyhttp.server.core.annotation.Api;
import com.tvd12.ezyhttp.server.core.annotation.Controller;
import com.tvd12.ezyhttp.server.core.annotation.DoPost;
import com.tvd12.ezyhttp.server.core.annotation.RequestBody;
import lombok.AllArgsConstructor;

import java.util.Collections;
import java.util.regex.Pattern;

@Api
@Controller("/api/v1/stack-reference")
@AllArgsConstructor
public class WebStackReferenceSubscriptionApiController {

    private final WebStackReferenceSubscriptionService subscriptionService;

    private static final Pattern EMAIL_PATTERN = Pattern.compile(
        "^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$"
    );

    @DoPost("/subscriptions")
    public ResponseEntity subscriptionsPost(
        @RequestBody WebStackReferenceSubscribeRequest request
    ) {
        String email = request.getEmail();
        if (email == null
            || email.length() > 120
            || !EMAIL_PATTERN.matcher(email.trim()).matches()
        ) {
            throw new HttpBadRequestException(Collections.singletonMap("email", "invalid"));
        }
        subscriptionService.subscribe(email, request.getSource());
        return ResponseEntity.noContent();
    }
}
