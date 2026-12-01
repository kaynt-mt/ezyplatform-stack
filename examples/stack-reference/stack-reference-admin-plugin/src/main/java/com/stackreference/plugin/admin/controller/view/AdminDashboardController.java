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
@EzyFeature("stack-reference")
@AllArgsConstructor
public class AdminDashboardController {

    private final AdminStackReferenceSettingService settingService;

    @DoGet("/dashboard")
    public View dashboardGet() {
        return View.builder()
            .template("stack-reference/dashboard")
            .addVariable("settings", settingService.getSettings())
            .addVariable("webUrl", settingService.getWebUrl())
            .addVariable("websocketUrl", settingService.getWebsocketUrl())
            .build();
    }
}
