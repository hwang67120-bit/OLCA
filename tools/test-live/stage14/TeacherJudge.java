import com.example.olca.coding.core.*;
import tools.jackson.databind.ObjectMapper;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

/** Receive one stored teacher response at a time via private stdin. No model client here. */
public class TeacherJudge {
    public static void main(String[] args) throws Exception {
        Path root=Path.of("").toAbsolutePath();
        Path work=Path.of(args[0]).toAbsolutePath();
        Path tasks=work.resolve("tasks");
        var mapper=new ObjectMapper();
        var runner=new CodingRunner(tasks,work.resolve("runs-"+args[1]),
            new JudgeRunner(root,"docker",600).withPolicyVersion("2"),"docker").firstOnly();
        var in=new BufferedReader(new InputStreamReader(System.in,StandardCharsets.UTF_8));
        System.out.println("READY");
        for (String line; (line=in.readLine())!=null;) {
            String[] pair=line.split(" ",2);
            String text=new String(Base64.getDecoder().decode(pair[1]),StandardCharsets.UTF_8);
            var result=runner.run(pair[0],new AnswerProvider(){
                public String source(int attempt) {return "stage14-ollama-teacher";}
                public String answer(AnswerRequest req) {return text;}
            });
            if(result.attempts().size()!=1 || result.memoryEnabled()) throw new IllegalStateException();
            var a=result.attempts().get(0);
            Path path=Path.of(result.runDirectory()).resolve("attempt-1");
            Map<String,Object> item=new LinkedHashMap<>();
            item.put("task",result.taskId());
            item.put("run",result.runId());
            item.put("status",result.status().name());
            item.put("outcome",a.outcome());
            item.put("image",a.imageId());
            item.put("hardcode",a.hardcodingSuspected());
            item.put("public",a.publicFailed());
            item.put("private",a.holdoutFailed());
            if(!text.equals(Files.readString(path.resolve("raw-response.txt")))) throw new IllegalStateException();
            if(a.imageId()!=null){
                if (!a.imageId().equals(System.getenv("OLCA_JUDGE_IMAGE_ID")) ||
                    !Files.readString(path.resolve("judge/policy-version.txt")).trim().equals("2"))
                    throw new IllegalStateException("judge environment");
            }
            if(result.status()==CodingRunResult.Status.PASS_FIRST_TRY) {
                var cases=mapper.readTree(Files.readString(path.resolve("judge/judge-result.json"))).path("cases");
                if(cases.size()!=50 || a.imageId()==null) throw new IllegalStateException("judge cases");
                for(var c:cases) if(!c.path("passed").asBoolean() || c.path("inputMutated").asBoolean())
                    throw new IllegalStateException("unexpected verdict");
                item.put("body",Files.readString(path.resolve("body.txt")).stripTrailing());
                item.put("prompt",Files.readString(path.resolve("prompt.txt")));
            }
            System.out.println(mapper.writeValueAsString(item));
        }
    }
}
