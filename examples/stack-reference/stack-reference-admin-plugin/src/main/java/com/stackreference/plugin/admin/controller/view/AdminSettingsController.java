package com.stackreference.plugin.admin.controller.view;

import com.stackreference.plugin.admin.service.AdminStackReferenceSettingService;
import com.tvd12.ezyfox.annotation.EzyFeature;
import com.tvd12.ezyhttp.server.core.annotation.Authenticated;
import com.tvd12.ezyhttp.server.core.annotation.Controller;
import com.tvd12.ezyhttp.server.core.annotation.DoGet;
import com.tvd12.ezyhttp.server.core.view.View;
import lombok.AllArgsConstructor;

@Controller
@Authenticated
@EzyFeature("settings_management")
@AllArgsConstructor
public class AdminSettingsController {

    private final AdminStackReferenceSettingService settingService;

    @DoGet("/settings")
    public View settingsGet() {
        return View.builder()
            .template("stack-reference/settings")
            .addVariable("settings", settingService.getSettings())
            .addVariable("webUrl", settingService.getWebUrl())
            .addVariable("enableSaveButton", Boolean.TRUE)
            .build();
    }
}
