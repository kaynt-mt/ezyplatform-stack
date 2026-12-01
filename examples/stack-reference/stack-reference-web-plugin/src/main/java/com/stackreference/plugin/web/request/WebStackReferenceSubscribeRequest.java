package com.stackreference.plugin.web.request;

import lombok.Data;

@Data
public class WebStackReferenceSubscribeRequest {
    private String email;
    private String source;
}
