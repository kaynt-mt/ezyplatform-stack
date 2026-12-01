package com.stackreference.plugin.test;

import org.youngmonkeys.devtools.pagination.PaginationClassesGenerator;

public class StackReferencePaginationClassesGenerator {

    public static void main(String[] args) throws Exception {
        new PaginationClassesGenerator(Object.class)
            .generate();
    }
}
