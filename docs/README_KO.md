# Like Buffett Skill 한국어 가이드

이 프로젝트는 Codex와 Claude에서 사용할 수 있는 Agent Skill입니다. 한국과 미국 상장주를 워렌 버핏과 찰리 멍거식 장기 복리주 관점으로 선별하고, 시장 지위, 경쟁사, 브랜드, 장기 성장 동력, 재무 품질, 내재가치, 안전마진, 10배주/100배주 시나리오를 함께 평가합니다.

## 이 스킬이 하는 일

- KRX와 미국 상장주 중 장기 10배주 또는 100배주 후보를 선별합니다.
- 버핏식 퀄리티 컴파운더와 고위험 100배 옵션 후보를 분리합니다.
- 최신 데이터 확인과 출처 표기를 강제합니다.
- 특정 종목의 버핏식 내재가치, 주당 적정가, 안전마진 매수가를 계산합니다.
- 점수표, 리스크 체크리스트, 리포트 템플릿, 보조 스크립트를 제공합니다.
- 후보 순위표와 종목별 리서치 섹션을 생성합니다.

## 설치

### Claude

깨끗한 ZIP을 만든 뒤 Claude custom Skill로 업로드하거나, 사용 중인 Claude Code skill 위치에 배치합니다.

```bash
make package
```

ZIP은 `dist/like-buffett-skill.zip`에 생성되며, 로컬 감사 산출물, 캐시, macOS 리소스 메타데이터를 제외합니다.

### Codex 로컬

Codex가 스캔하는 skill 경로에 폴더를 배치합니다.

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
cp -R like-buffett-skill "${CODEX_HOME:-$HOME/.codex}/skills/like-buffett"
```

저장소 범위 skill로 쓰려면 다음처럼 배치할 수 있습니다.

```bash
mkdir -p .agents/skills
cp -R like-buffett-skill .agents/skills/like-buffett
```

## 빠른 시작

1. 에이전트에게 요청합니다: "like-buffett 스킬로 한국과 미국 상장주 중 장기 10배주 후보를 찾아줘."
2. 에이전트는 최신 재무 데이터, 공시, IR 자료를 수집해야 합니다.
3. 정량 프리스크리닝 스크립트를 선택적으로 사용할 수 있습니다.

```bash
python scripts/score_companies.py examples/sample_companies.csv --output /tmp/screened.csv
```

4. `templates/company_card_schema.json` 형식으로 회사 카드를 채웁니다.
5. Markdown 리포트를 생성합니다.

```bash
python scripts/build_report_from_cards.py examples/sample_company_cards.json --output /tmp/report.md
```

특정 종목의 내재가치를 계산하려면 다음을 사용할 수 있습니다.

```bash
python scripts/calculate_intrinsic_value.py examples/sample_intrinsic_value_input.json --output /tmp/intrinsic_value.json
python scripts/calculate_intrinsic_value.py examples/sample_intrinsic_value_input.json --format markdown --output /tmp/intrinsic_value.md
```

## 한국어 요청 예시

- "워렌 버핏처럼 한국 주식 중 장기 복리주 후보를 찾아줘."
- "미국 상장주 중 10배주 가능성이 있는 회사를 점수화해줘."
- "SK 하이닉스의 내재가치를 버핏식으로 계산해줘."
- "이 종목의 안전마진 기준 매수 가능 가격을 알려줘."
- "100배주 가능성은 있지만 리스크가 큰 후보를 따로 분리해서 보여줘."

## 중요한 제한사항

- 이 프로젝트는 수익을 보장하지 않으며 개인화된 투자 조언을 제공하지 않습니다.
- 보조 스크립트는 데이터 제공자가 아닙니다. 사용자가 제공하거나 에이전트가 수집한 데이터를 점수화합니다.
- 내재가치 결과는 시나리오 기반 추정치이며 가격 목표나 투자 권유가 아닙니다.
- 실시간 가격, 공시, 기업 자료는 스킬을 사용할 때마다 새로 확인해야 합니다.
- 100배주 후보는 의도적으로 투기적 성격이 강하므로 버핏식 퀄리티 후보와 분리해야 합니다.
