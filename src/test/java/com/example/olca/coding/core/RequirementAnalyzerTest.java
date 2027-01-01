package com.example.olca.coding.core;

import org.junit.jupiter.api.Test;

import static com.example.olca.coding.core.RequirementAnalyzer.Fact.*;
import static org.assertj.core.api.Assertions.assertThat;

class RequirementAnalyzerTest {
    private RequirementAnalyzer.Analysis analyze(String text) {
        return RequirementAnalyzer.analyze("java", "public static int f(List<Integer> data)", text);
    }

    @Test void ignoresExamplesAndInputGuarantees() {
        assertThat(analyze("예를 들어 두 위치를 비교한다.\n예시: 이웃한 값\n서로 다른 값이 두 개 이상 들어 있다.")
                .evidence()).isEmpty();
    }

    @Test void distinguishesIndexUseFromReturn() {
        assertThat(analyze("서로 다른 두 위치의 거리 중 최솟값을 반환한다.").evidence())
                .containsKey(POSITION_PAIR).doesNotContainKey(INDEX_RESULT);
        assertThat(analyze("가장 앞의 인덱스를 반환한다.").evidence()).containsKey(INDEX_RESULT);
    }

    @Test void orderAndRepetitionAreIndependent() {
        assertThat(analyze("입력에서 처음 등장한 순서를 따른다.").evidence())
                .containsKey(STABLE_FILTER).doesNotContainKey(KEEP_REPEATS);
        assertThat(analyze("같은 값이 여러 번 나오면 나온 횟수만큼 센다.").evidence())
                .containsKey(KEEP_REPEATS).doesNotContainKey(FREQUENCY);
    }

    @Test void unsupportedDeclarationAndNegativeInstruction() {
        var result = RequirementAnalyzer.analyze("python", "unknown", "회전하지 않는다. 중복 제거를 하지 않는다.");
        assertThat(result.declaration()).isNull();
        assertThat(result.evidence()).isEmpty();
    }

    @Test void noGuessFromIdentifierOrExamples() {
        var result = RequirementAnalyzer.analyze("python", "def rotate(values: list[int]) -> int:", "정수를 반환한다.");
        assertThat(result.declaration().returns()).isEqualTo("int");
        assertThat(result.evidence()).isEmpty();
    }

    @Test void rotationDoesNotImplyComparisonThreshold() {
        var result = analyze("두 칸 돌린 목록이다. k가 길이보다 크면 길이로 나눈다.");
        assertThat(result.evidence()).containsOnlyKeys(ROTATION,LENGTH_DIVISOR);
    }

    @Test void negativeWithParticleIsNotDeduplication() {
        assertThat(analyze("중복을 제거하지 않는다. 같은 값도 모두 유지한다.").evidence())
                .doesNotContainKey(DISTINCT);
    }

    @Test void frequencyIsNotRequiredWhenExplicitlyIgnored() {
        assertThat(analyze("빈도와 무관하게 서로 다른 값의 개수를 반환한다.").evidence())
                .containsKey(DISTINCT).doesNotContainKey(FREQUENCY);
    }

    @Test void returnOfDistanceIsNotReturnOfAnIndex() {
        assertThat(analyze("같은 값의 두 위치의 차이를 반환한다.").evidence())
                .containsKey(POSITION_PAIR).doesNotContainKey(INDEX_RESULT);
    }
}
