import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Set;
import jdk.internal.org.objectweb.asm.ClassReader;
import jdk.internal.org.objectweb.asm.ClassVisitor;
import jdk.internal.org.objectweb.asm.Handle;
import jdk.internal.org.objectweb.asm.MethodVisitor;
import jdk.internal.org.objectweb.asm.Opcodes;

/** Inspect compiled instructions without loading the answer class. Requires the judge JDK 21. */
public final class AnswerPolicy extends ClassVisitor {
    private static final Set<String> TYPES = Set.of(
        "java/lang/Object", "java/lang/Integer", "java/lang/Number", "java/lang/Boolean",
        "java/lang/String", "java/lang/Math", "java/lang/Iterable", "java/lang/IllegalArgumentException",
        "java/util/List", "java/util/Set", "java/util/Map", "java/util/Map$Entry", "java/util/Collection",
        "java/util/ArrayList", "java/util/LinkedList", "java/util/HashSet", "java/util/LinkedHashSet",
        "java/util/TreeSet", "java/util/HashMap", "java/util/LinkedHashMap", "java/util/TreeMap",
        "java/util/Objects", "java/util/Iterator", "java/util/ListIterator", "java/util/Collections", "java/util/Arrays",
        "java/util/stream/Stream", "java/util/stream/Collectors", "java/util/stream/IntStream");
    private static final Set<String> OPERATIONS = Set.of(
        "<init>", "valueOf", "intValue", "equals", "compare", "compareTo", "size", "isEmpty",
        "get", "getOrDefault", "put", "putIfAbsent", "contains", "containsKey", "containsAll",
        "add", "addAll", "set", "remove", "removeAll", "clear", "indexOf", "lastIndexOf",
        "iterator", "listIterator", "hasNext", "next", "keySet", "entrySet", "getKey", "getValue",
        "of", "copyOf", "asList", "emptyList", "singletonList", "sort", "reverse", "toArray",
        "requireNonNull", "subList", "reverseOrder", "filter", "map", "stream", "distinct", "sorted", "collect", "toList", "boxed", "sum", "min", "max", "abs");

    private static final Set<String> FUNCTION_TYPES = Set.of(
        "java/util/function/Predicate", "java/util/function/Function", "java/util/function/Consumer",
        "java/util/function/ToIntFunction", "java/util/Comparator");

    private static boolean dataOperation(String owner, String name) {
        return TYPES.contains(owner) && OPERATIONS.contains(name);
    }

    private AnswerPolicy() { super(Opcodes.ASM8); }

    private static void require(boolean permitted, String operation) {
        if (!permitted) throw new SecurityException("Unsupported answer operation: " + operation);
    }

    @Override public MethodVisitor visitMethod(int access, String name, String descriptor,
                                                 String signature, String[] exceptions) {
        require((access & (Opcodes.ACC_NATIVE | Opcodes.ACC_SYNCHRONIZED)) == 0, name);
        return new MethodVisitor(api) {
            @Override public void visitMethodInsn(int op, String owner, String method, String desc, boolean iface) {
                require(dataOperation(owner, method), owner + "." + method);
            }
            @Override public void visitFieldInsn(int op, String owner, String field, String desc) {
                require(false, owner + "." + field);
            }
            @Override public void visitTypeInsn(int op, String type) {
                require(TYPES.contains(type), type);
            }
            @Override public void visitLdcInsn(Object value) {
                require(value instanceof Number || value instanceof String, "dynamic or class constant");
            }
            @Override public void visitInvokeDynamicInsn(String method, String desc, Handle handle, Object... args) {
                String result = jdk.internal.org.objectweb.asm.Type.getReturnType(desc).getInternalName();
                require(FUNCTION_TYPES.contains(result)
                    && handle.getOwner().equals("java/lang/invoke/LambdaMetafactory")
                    && handle.getName().equals("metafactory")
                    && args.length == 3 && args[1] instanceof Handle, "dynamic invocation");
                Handle target = (Handle) args[1];
                // Synthetic lambda bodies in Solution are visited by this same verifier.
                require((target.getOwner().equals("Solution") && target.getName().startsWith("lambda$"))
                    || dataOperation(target.getOwner(), target.getName()), "lambda target");
            }
        };
    }

    public static void main(String[] args) throws IOException {
        Path directory = Path.of(args[0]);
        try (var files = Files.list(directory)) {
            require(files.count() == 1, "additional class");
            new ClassReader(Files.readAllBytes(directory.resolve("Solution.class")))
                .accept(new AnswerPolicy(), ClassReader.SKIP_DEBUG | ClassReader.SKIP_FRAMES);
        } catch (SecurityException denied) {
            System.err.println(denied.getMessage());
            System.exit(51);
        }
    }
}
