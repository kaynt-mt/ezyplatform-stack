package com.stackreference.plugin.admin.controller.api;

import com.stackreference.plugin.admin.model.AdminStackReferenceSettings;
import com.stackreference.plugin.admin.service.AdminStackReferenceSettingService;
import com.stackreference.plugin.admin.validator.AdminStackReferenceSettingsValidator;
import com.tvd12.ezyfox.annotation.EzyFeature;
import com.tvd12.ezyhttp.core.response.ResponseEntity;
import com.tvd12.ezyhttp.server.core.annotation.Api;
import com.tvd12.ezyhttp.server.core.annotation.Authenticated;
import com.tvd12.ezyhttp.server.core.annotation.Controller;
import com.tvd12.ezyhttp.server.core.annotation.DoGet;
import com.tvd12.ezyhttp.server.core.annotation.DoPut;
import com.tvd12.ezyhttp.server.core.annotation.RequestBody;
import lombok.AllArgsConstructor;

@Api
@Authenticated
@Controller("/api/v1")
@EzyFeature("settings_management")
@AllArgsConstructor
public class AdminApiSettingController {

    private final AdminStackReferenceSettingService settingService;
    private final AdminStackReferenceSettingsValidator settingsValidator;

    @DoGet("/settings")
    public AdminStackReferenceSettings settingsGet() {
        return settingService.getSettings();
    }

    @DoPut("/settings")
    public ResponseEntity settingsPut(
        @RequestBody AdminStackReferenceSettings request
    ) {
        settingsValidator.validate(request);
        settingService.saveSettings(request);
        return ResponseEntity.noContent();
    }
}
