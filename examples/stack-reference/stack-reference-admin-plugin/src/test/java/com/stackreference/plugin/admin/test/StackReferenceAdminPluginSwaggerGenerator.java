package com.stackreference.plugin.admin.test;

import org.youngmonkeys.devtools.swagger.SwaggerGenerator;

import java.io.File;

public class StackReferenceAdminPluginSwaggerGenerator {

    public static void main(String[] args) throws Exception {
        SwaggerGenerator swaggerGenerator = new SwaggerGenerator(
            "com.stackreference.plugin.admin.controller"
        );
        String filePath = "src/test/resources/static/files/swagger.yaml";
        File srcFolder = new File("src");
        if (!srcFolder.exists()) {
            filePath = "stack-reference-admin-plugin/" + filePath;
        }
        swaggerGenerator.generateToFile(filePath);
    }
}
