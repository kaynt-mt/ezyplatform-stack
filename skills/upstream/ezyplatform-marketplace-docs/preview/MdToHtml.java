import com.tvd12.ezyfox.stream.EzyAnywayInputStreamLoader;
import org.youngmonkeys.markdown.converter.MarkdownToHtmlConverter;
import org.youngmonkeys.markdown.manager.ProgrammingKeywordManager;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.HashMap;

public class MdToHtml {
    public static void main(String[] args) throws Exception {
        String markdown = new String(Files.readAllBytes(Paths.get(args[0])), StandardCharsets.UTF_8);
        MarkdownToHtmlConverter converter = new MarkdownToHtmlConverter(
            new ProgrammingKeywordManager(new EzyAnywayInputStreamLoader())
        );
        String html = converter.convert(markdown, new HashMap<>());
        Files.write(Paths.get(args[1]), html.getBytes(StandardCharsets.UTF_8));
    }
}
