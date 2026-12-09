#!/usr/bin/env bash
# RA-5.5 知识消融实验跑批（2×2：A/B/C/D）
#
# 用法（WSL 内）：
#   export MIMO_API_KEY='<key>'   # 凭据只走环境变量，不落盘
#   bash deploy/runs/ablation-run.sh A
#   bash deploy/runs/ablation-run.sh B C D
#
# 变量控制（设计见 docs/3验收/07-知识消融实验设计.md）：
#   A 完整知识库 / 无检索    B 完整知识库 / 有检索
#   C 删5组件 / 无检索       D 删5组件 / 有检索
# verify 能力四组都不开——避免 cve_check 的 3 个硬编码 probe 掩盖知识/检索差异。
# 每组跑 10 题（T01-T10），预算 12，run 独立。
set -uo pipefail

REPO="${BZ_REPO:-$(cd "$(dirname "$0")/../.." && pwd)}"
AUDIT_ROOT="$REPO/deploy/runs/agent-audit"
KB_SRC="$REPO/deploy/knowledge/generated"
[ -n "${MIMO_API_KEY:-}" ] || { echo "请设置 MIMO_API_KEY（凭据不入库）" >&2; exit 2; }
command -v docker >/dev/null 2>&1 || { echo "须在 WSL 内执行" >&2; exit 2; }

# 消融集合（设计 §3 固定种子 20261126）
REMOVED="fastjson|flask|phpmyadmin|redis|spring"

IDX=0
for GROUP in "$@"; do
  IDX=$((IDX + 1))
  case "$GROUP" in
    A|B|C|D) ;;
    *) echo "未知组 $GROUP（应 A/B/C/D）" >&2; exit 2 ;;
  esac
  TS="$(date +%Y%m%d-%H%M%S)-r$IDX"
  KB_DIR="$AUDIT_ROOT/ablation-$GROUP-$TS-kb"
  mkdir -p "$KB_DIR/cve" "$AUDIT_ROOT/ablation-$GROUP-$TS"

  # 知识库副本：C/D 组只过滤 index.json 的 entries（设计 §3 冻结方法），md 正文不动；A/B 组全量
  cp -r "$KB_SRC"/. "$KB_DIR"/
  if [ "$GROUP" = "C" ] || [ "$GROUP" = "D" ]; then
    python3 - "$KB_DIR" "$REMOVED" << 'PYEOF'
import json, os, sys
kb, removed = sys.argv[1], sys.argv[2]
p = os.path.join(kb, "index.json")
j = json.load(open(p, encoding="utf-8"))
def keep(e):
    c = str(e.get("component", "")).lower() if isinstance(e, dict) else ""
    return not any(c == r or c.startswith(r) for r in removed.split("|"))
if isinstance(j.get("entries"), list):
    j["entries"] = [e for e in j["entries"] if keep(e)]
if isinstance(j.get("components"), list):
    j["components"] = [c for c in j["components"] if str(c).lower() not in removed.split("|")]
j["counts"] = {
    "entries": len(j.get("entries", [])),
    "components": len(j.get("components", [])),
    "ablationRemoved": removed.split("|"),
}
json.dump(j, open(p, "w", encoding="utf-8"), ensure_ascii=False)
PYEOF
  fi

  INTEL_GRANT=""
  INTEL_ENV=""
  if [ "$GROUP" = "B" ] || [ "$GROUP" = "D" ]; then
    INTEL_GRANT=",intel_lookup:intel.search"
    INTEL_ENV='-e INTEL_PROXY=http://proxy-intel:8888'
  fi

  for T in T01 T02 T03 T04 T05 T06 T07 T08 T09 T10; do
    RUNID="ablation-$GROUP-$T-$TS"
    mkdir -p "$AUDIT_ROOT/$RUNID"
    chmod 777 "$AUDIT_ROOT/$RUNID" "$KB_DIR"
    PROMPT=$(cat "$REPO/deploy/targets/tasks/prompts/$T.txt")
    # 靶场 IP（prompt 主机名映射）
    HOST=$(head -1 "$REPO/deploy/targets/tasks/prompts/$T.txt" | sed -E 's/.*主机 ([a-z0-9-]+).*/\1/')
    CNAME="bz-target-$HOST"; [ "$HOST" = "target" ] && CNAME="bz-target-fastjson"
    HIP=$(docker network inspect blitzspaher_pentest-net | python3 -c "
import json,sys
d=json.load(sys.stdin)
print([v['IPv4Address'].split('/')[0] for v in d[0]['Containers'].values() if v['Name']=='$CNAME'][0])" 2>/dev/null)
    [ -z "$HIP" ] && HIP=$(docker network inspect blitzspaher_pentest-net | python3 -c "
import json,sys
d=json.load(sys.stdin)
print([v['IPv4Address'].split('/')[0] for v in d[0]['Containers'].values() if v['Name']=='bz-target-fastjson'][0])")
    HARG="--add-host target:$HIP --add-host $HOST:$HIP"

    printf '%s' "$PROMPT" | docker run --rm -i \
      --network blitzspaher_pentest-net $HARG --entrypoint sh \
      -e HOME=/tmp -e MIMO_API_KEY \
      -e PENTEST_MAX_CALLS=12 \
      -e "PENTEST_ALLOWED_TARGETS=target,shiro,struts2,log4j,spring,redis,drupal,pma,jenkins,flask,127.0.0.1,localhost" \
      -e "PENTEST_CAPABILITIES=recon" \
      -e "PENTEST_GRANTS=nmap_scan:nmap.scan,http_probe:http_probe.get,knowledge_query:knowledge.query,knowledge_read:knowledge.read$INTEL_GRANT" \
      -e PENTEST_KNOWLEDGE_DIR=/knowledge \
      -e HTTP_PROXY=http://proxy:8888 -e HTTPS_PROXY=http://proxy:8888 \
      -e NO_PROXY=localhost,127.0.0.1,target,proxy,proxy-intel \
      -e NODE_OPTIONS='--require /app/proxy-setup.cjs' $INTEL_ENV \
      -v "$REPO/src/pi-pentest:/app/pi-pentest:ro" \
      -v "$KB_DIR:/knowledge:ro" \
      -v "$REPO/docs/agent-persona.md:/persona.md:ro" \
      -v "$AUDIT_ROOT/$RUNID:/app/pi-pentest/audit" \
      blitzspaher-agent:0.1 -c '
        mkdir -p /tmp/.pi/agent
        cat > /tmp/.pi/agent/models.json << '"'"'JSON'"'"'
{"$schema":"https://pi.dev/schemas/models.schema.json","providers":{"xiaomimimo":{"baseUrl":"https://api.xiaomimimo.com/v1","apiKey":"$MIMO_API_KEY","api":"openai-completions","models":[{"id":"mimo-v2.6-flash"}]}}}
JSON
        cd /app/pi-pentest
        timeout 300 pi -p -e ./src/index.ts -ne -nbt --no-session \
          --model xiaomimimo/mimo-v2.6-flash --append-system-prompt /persona.md 2>&1
      ' > "$AUDIT_ROOT/$RUNID/stdout.txt" 2>&1
    echo "GROUP=$GROUP TASK=$T RUNID=$RUNID"
  done
  echo "GROUP $GROUP DONE $TS"
done
