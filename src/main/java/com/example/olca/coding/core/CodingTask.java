package com.example.olca.coding.core;

import java.io.IOException;
import java.io.StringReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Properties;
import java.util.regex.Pattern;

/**
 * 과제 폴더 하나를 읽은 결과. 폴더의 파일은 판정 측 소유이며 실행 중에 바뀌지 않아야 한다.
 */
public record CodingTask(
        String id,
        Path directory,
        String language,
        String answerFileName,
        String methodName,
        String signature,
        String requirement,
        String template
) {
    public static final String BODY_BEGIN = "OLCA_BODY_BEGIN";
    public static final String BODY_END = "OLCA_BODY_END";

    private static final Pattern TASK_ID = Pattern.compile("[a-z0-9][a-z0-9-]{0,63}");

    public static CodingTask load(Path tasksRoot, String taskId) throws IOException {
        if (taskId == null || !TASK_ID.matcher(taskId).matches()) {
            throw new IllegalArgumentException("Invalid task id: " + taskId);
        }
        Path directory = tasksRoot.resolve(taskId).toAbsolutePath().normalize();
        if (!Files.isDirectory(directory)) {
            throw new IllegalArgumentException("Unknown task: " + taskId);
        }

        Properties properties = new Properties();
        properties.load(new StringReader(read(directory.resolve("task.properties"))));
        String answerFileName = required(properties, "answerFile");
        String template = read(directory.resolve(answerFileName));
        if (count(template, BODY_BEGIN) != 1 || count(template, BODY_END) != 1) {
            throw new IllegalStateException("Template must contain each body marker exactly once: " + taskId);
        }

        return new CodingTask(
                taskId,
                directory,
                required(properties, "language"),
                answerFileName,
                required(properties, "methodName"),
                required(properties, "signature"),
                read(directory.resolve("task.md")).strip(),
                template
        );
    }

    private static String read(Path path) throws IOException {
        return Files.readString(path, StandardCharsets.UTF_8);
    }

    private static String required(Properties properties, String key) {
        String value = properties.getProperty(key);
        if (value == null || value.isBlank()) {
            throw new IllegalStateException("Missing task property: " + key);
        }
        return value.strip();
    }

    private static int count(String text, String token) {
        int count = 0;
        for (int index = text.indexOf(token); index >= 0; index = text.indexOf(token, index + token.length())) {
            count++;
        }
        return count;
    }
}
