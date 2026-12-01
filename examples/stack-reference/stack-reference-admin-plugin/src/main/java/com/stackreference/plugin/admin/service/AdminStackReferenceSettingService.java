package com.stackreference.plugin.admin.service;

import com.stackreference.plugin.admin.model.AdminStackReferenceSettings;
import com.tvd12.ezyfox.bean.annotation.EzySingleton;
import lombok.AllArgsConstructor;
import org.youngmonkeys.ezyplatform.admin.service.AdminSettingService;

import static com.stackreference.plugin.admin.model.AdminStackReferenceSettings.SETTING_NAME;

@EzySingleton
@AllArgsConstructor
public class AdminStackReferenceSettingService {

    private final AdminSettingService settingService;

    public AdminStackReferenceSettings getSettings() {
        return settingService.getObjectValue(
            SETTING_NAME,
            AdminStackReferenceSettings.class,
            new AdminStackReferenceSettings()
        );
    }

    public void saveSettings(AdminStackReferenceSettings settings) {
        settingService.setObjectValue(SETTING_NAME, settings);
        settingService.setLastUpdateTime(SETTING_NAME);
    }

    public String getWebUrl() {
        return settingService.getWebUrl();
    }

    public String getWebsocketUrl() {
        return settingService.getWebsocketUrl();
    }
}
