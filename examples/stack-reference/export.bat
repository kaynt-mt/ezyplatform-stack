mvn -pl . clean install & ^
mvn -pl stack-reference-sdk clean install & ^
mvn -pl stack-reference-admin-plugin clean install -Pexport,\!test & ^
mvn -pl stack-reference-web-plugin clean install -Pexport,\!test & ^
ezy.bat package & ^
ezy.bat export
