#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_COMBINED_FIXED_ADMISSION result=fail phase=%s\n' "$1"; exit 78; }
repo=worldneedme/ez-theme-build
ref=refs/heads/ci/hark-demo-date-geometry-immutable-stage-20261227-r5
workflow=.github/workflows/hark-demo-date-geometry-immutable-stage-20261227-r5.yml
marker=ci/hark-demo-date-geometry-immutable-stage-20261227-r5.request
accepted_t=c8bb72e42c2a8604a72eb95def17d05510949e64
accepted_c=3b298814a48a90806ad4db7a75bd2c4038887ebc
accepted_run=51990044053
accepted_branch=ci/hark-demo-date-geometry-precheck-20261227-r4
accepted_marker=ci/hark-demo-date-geometry-precheck-r4.request
[[ "${VERIFY_FULL_RECEIPT:-0}" == 1 ]] || fail receipt_context
bash ci/hark-demo-date-geometry-immutable-stage-20261227-r5-guard.sh
p=$(mktemp -d -- "$RUNNER_TEMP/hark-combined-release-receipt.XXXXXXXX")
trap 'rm -rf -- "$p"' EXIT
read_api() {
  curl -fsSL --proto '=https' --proto-redir '=https' --max-redirs 2 --retry 2 --max-time 25 \
    -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' \
    "https://api.github.com/repos/worldneedme/ez-theme-build/actions/$1" > "$p/$2"
}
read_api "runs/$accepted_run" run || fail run
read_api "runs/$accepted_run/attempts/1/jobs?per_page=100" jobs || fail jobs
curl -fsSL --proto '=https' --proto-redir '=https' --max-redirs 2 --retry 2 --max-time 25 -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' "https://api.github.com/repos/$repo/commits/$accepted_t" > "$p/accepted-commit" || fail accepted_commit
jq -e --arg t "$accepted_t" --arg c "$accepted_c" --arg f "$accepted_marker" '.sha==$t and (.parents|length)==1 and .parents[0].sha==$c and (.files|length)==1 and .files[0].filename==$f and .files[0].status=="added"' "$p/accepted-commit" >/dev/null || fail accepted_ancestry
jq -e --arg t "$accepted_t" --arg b "$accepted_branch" --arg r "$repo" --argjson id "$accepted_run" '.id==$id and .head_sha==$t and .head_branch==$b and .repository.full_name==$r and .head_repository.full_name==$r and .event=="push" and .status=="completed" and .conclusion=="success" and .run_attempt==1' "$p/run" >/dev/null || fail accepted_status
jq -e --argjson n 17 --argjson jobs '[{"id":160745953955,"name":"admission"},{"id":160746028821,"name":"geometry_webkit_normal"},{"id":160746028822,"name":"snow"},{"id":160746028828,"name":"grid"},{"id":160746028871,"name":"notice"},{"id":160746028884,"name":"geometry_chromium_reduced"},{"id":160746028886,"name":"geometry_webkit_reduced"},{"id":160746028893,"name":"geometry_chromium_normal"},{"id":160746028913,"name":"chromium / arm"},{"id":160746028939,"name":"chromium_width / arm"},{"id":160746028969,"name":"webkit_static / arm"},{"id":160746029005,"name":"webkit_width / arm"},{"id":160746029057,"name":"webkit / arm"},{"id":160746029078,"name":"webkit_ui / arm"},{"id":160746029093,"name":"chromium_ui / arm"},{"id":160746029107,"name":"webkit_route / arm"},{"id":160751306311,"name":"verdict"}]' '.total_count==$n and (.jobs|length)==$n and ([.jobs[]|{id,name}]|sort_by(.id))==($jobs|sort_by(.id)) and all(.jobs[];.status=="completed" and .conclusion=="success" and .run_attempt==1)' "$p/jobs" >/dev/null || fail jobs_exact
read_api jobs/160751306311/logs verdict || fail verdict
grep -E 'HARK_WIDTH_ARTIFACT manifest=de9221699e8b592e23cb4bdabcc37af5b14e104e75833e2f1f44cf9768f63fcd index=a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47 outputs=413 arms=15 logical_arms=11 date_geometry_only=1 geometry_candidate_jobs=4 old_negative_runtime=0 scope=verified[[:space:]]*$' "$p/verdict" >/dev/null || fail aggregate_manifest
grep -E 'HARK_DEMO_WIRE files=409 sha=b92d63cbb93eac700b6615e9ca9a7ae6cb482155502e46fa39712386ced77f05[[:space:]]*$' "$p/verdict" >/dev/null || fail aggregate_wire
grep -E 'HARK_WEBKIT_SUM_BUDGET total_seconds=900 original_cap=1140[[:space:]]*$' "$p/verdict" >/dev/null || fail aggregate_budget
for job_id in 160746028821 160746028886 160746028884 160746028893; do
  read_api "jobs/$job_id/logs" geom || fail geometry
  grep -E 'HARK_GEOMETRY_REGRESSION_SPLIT_SUMMARY engine=(webkit|chromium) lane=candidate mode=(normal|cold-reduced) arms=1 failures=0 exact_index=a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47 candidate_source=de8a5faba80e11a6c713b44f7e5b1cfab2129603 old_negative_runtime=0 prior_static_reference=30b41888 native_transition=1 source_unmodified=1 release_eligible=0 deployment=0 production=0[[:space:]]*$' "$p/geom" >/dev/null || fail geometry_receipt
done
r1_run=51993504788
r1_trigger=689df4f78976486c828157510e5f4e64223d7af3
r1_control=8b60265ed35992766c936c836fb967e57f7db9c6
r1_branch=ci/hark-demo-date-geometry-fixed-release-20261227
r1_marker=ci/hark-demo-date-geometry-fixed-release-20261227.request
read_api "runs/$r1_run" r1-run || fail r1_run
read_api "runs/$r1_run/attempts/1/jobs?per_page=100" r1-jobs || fail r1_jobs
curl -fsSL --proto '=https' --proto-redir '=https' --max-redirs 2 --retry 2 --max-time 25 -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' "https://api.github.com/repos/$repo/commits/$r1_trigger" >"$p/r1-commit" || fail r1_commit
jq -e --arg t "$r1_trigger" --arg c "$r1_control" --arg f "$r1_marker" '.sha==$t and (.parents|length)==1 and .parents[0].sha==$c and (.files|length)==1 and .files[0].filename==$f and .files[0].status=="added"' "$p/r1-commit" >/dev/null || fail r1_ancestry
jq -e --arg t "$r1_trigger" --arg b "$r1_branch" --arg r "$repo" --argjson id "$r1_run" '.id==$id and .head_sha==$t and .head_branch==$b and .repository.full_name==$r and .head_repository.full_name==$r and .event=="push" and .status=="completed" and .conclusion=="failure" and .run_attempt==1' "$p/r1-run" >/dev/null || fail r1_status
jq -e '
 .total_count==2 and (.jobs|length)==2 and
 ([.jobs[]|{id,name,conclusion}]|sort_by(.id))==[{id:160756983932,name:"build",conclusion:"success"},{id:160757505081,name:"deploy-demo / Deploy Dist & 3-Round Live HTTPS Smoke",conclusion:"failure"}] and
 all(.jobs[];.status=="completed" and .run_attempt==1) and
 ([.jobs[]|select(.id==160756983932)|.steps[]|select(.number>=9 and .number<=11)|.conclusion]==["success","success","success"]) and
 ([.jobs[]|select(.id==160757505081)|.steps[]|select(.number==25)|{name,conclusion}]==[{name:"Verify real old fixed alias in this runner before changing alias",conclusion:"failure"}]) and
 ([.jobs[]|select(.id==160757505081)|.steps[]|select(.number==26)|{name,conclusion}]==[{name:"Stage immutable date geometry Hark candidate and verify its exact files before switching the fixed alias",conclusion:"skipped"}]) and
 ([.jobs[]|select(.id==160757505081)|.steps[]|select(.number>=26 and .number<=48)]|length)==23 and
 all(.jobs[]|select(.id==160757505081)|.steps[]|select(.number>=26 and .number<=48);.conclusion=="skipped")
 ' "$p/r1-jobs" >/dev/null || fail r1_jobs_exact
read_api jobs/160756983932/logs r1-build || fail r1_build
grep -E 'HARK_SCREEN_EDGE_DIST result=pass sha=332022b3858d8c9b37f6ff85443a95e5d227ca7a index=a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47 wire=b92d63cbb93eac700b6615e9ca9a7ae6cb482155502e46fa39712386ced77f05[[:space:]]*$' "$p/r1-build" >/dev/null || fail r1_sealed_dist
read_api jobs/160757505081/logs r1-deploy || fail r1_deploy
grep -E 'HARK_COMBINED_COLD_SIDE old-live immutable_index=915d0f561786456e82d32f85834ff6af1a775d040dbc83b8c4373d5498ab33c2[[:space:]]*$' "$p/r1-deploy" >/dev/null || fail r1_old_alias
grep -E 'HARK_SLEIGH_STATIC result=fail reason=page.evaluate: Error: static-atomic-ready .*"reason":"frame-deadline"' "$p/r1-deploy" >/dev/null || fail r1_old_deadline
! grep -Eq '^[^[:space:]]+[[:space:]]+(DEMO_CANDIDATE_TRANSACTION release=|DEMO_ALIAS_ASSIGNED=|VERCEL_CANDIDATE_READY deployment=)' "$p/r1-deploy" || fail r1_candidate_created
printf 'HARK_FIXED_R2_SEAL_REUSE build_run=51993504788 build_job=160756983932 dist=332022b3858d8c9b37f6ff85443a95e5d227ca7a old_failure_step=25 candidate_skipped=1 alias_write=0\n'
r2_run=51996912452
r2_trigger=1374cd74f32ea8c7cf4ab2aaa6c9e0fa763b8407
r2_control=2698b806a81c270a27db5abf33b77dd6eac2b990
r2_branch=ci/hark-demo-date-geometry-fixed-release-20261227-r2
r2_marker=ci/hark-demo-date-geometry-fixed-release-20261227-r2.request
read_api "runs/$r2_run" r2-run || fail r2_run
read_api "runs/$r2_run/attempts/1/jobs?per_page=100" r2-jobs || fail r2_jobs
curl -fsSL --proto '=https' --proto-redir '=https' --max-redirs 2 --retry 2 --max-time 25 -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' "https://api.github.com/repos/$repo/commits/$r2_trigger" >"$p/r2-commit" || fail r2_commit
jq -e --arg t "$r2_trigger" --arg c "$r2_control" --arg f "$r2_marker" '.sha==$t and (.parents|length)==1 and .parents[0].sha==$c and (.files|length)==1 and .files[0].filename==$f and .files[0].status=="added"' "$p/r2-commit" >/dev/null || fail r2_ancestry
jq -e --arg t "$r2_trigger" --arg b "$r2_branch" --arg r "$repo" --argjson id "$r2_run" '.id==$id and .head_sha==$t and .head_branch==$b and .repository.full_name==$r and .head_repository.full_name==$r and .event=="push" and .status=="completed" and .conclusion=="failure" and .run_attempt==1' "$p/r2-run" >/dev/null || fail r2_status
jq -e --argjson wanted '[{"id":160767798478,"name":"admission","conclusion":"success"},{"id":160767881865,"name":"old-static-chromium-global / arm","conclusion":"success"},{"id":160767881886,"name":"old-static-chromium-1440-dark / arm","conclusion":"success"},{"id":160767881928,"name":"old-static-chromium-320-light / arm","conclusion":"success"},{"id":160767881932,"name":"old-static-chromium-390-light / arm","conclusion":"success"},{"id":160767881943,"name":"old-static-chromium-1440-light / arm","conclusion":"success"},{"id":160767881946,"name":"old-static-webkit-ordinary / arm","conclusion":"failure"},{"id":160767881960,"name":"old-static-chromium-ordinary / arm","conclusion":"success"},{"id":160767881961,"name":"old-static-chromium-390-dark / arm","conclusion":"success"},{"id":160767881995,"name":"old-static-webkit-320-light / arm","conclusion":"success"},{"id":160767881997,"name":"old-static-webkit-1440-light / arm","conclusion":"success"},{"id":160767882008,"name":"old-static-webkit-390-dark / arm","conclusion":"success"},{"id":160767882009,"name":"old-static-webkit-global / arm","conclusion":"failure"},{"id":160767882024,"name":"old-static-webkit-1440-dark / arm","conclusion":"failure"},{"id":160767882039,"name":"old-static-webkit-390-light / arm","conclusion":"success"},{"id":160768851086,"name":"old_verdict","conclusion":"skipped"},{"id":160768851438,"name":"deploy-demo","conclusion":"skipped"}]' '
 .total_count==17 and (.jobs|length)==17 and
 ([.jobs[]|{id,name,conclusion}]|sort_by(.id))==($wanted|sort_by(.id)) and
 all(.jobs[];.status=="completed" and .run_attempt==1)
 ' "$p/r2-jobs" >/dev/null || fail r2_jobs_exact
for id in 160767881946 160767882009; do
 read_api "jobs/$id/logs" r2-io || fail r2_io
 grep -E 'HARK_HOST_READY .*"result":"fail","reason":"deadline_no_ready_streak"' "$p/r2-io" >/dev/null || fail r2_io_reason
done
read_api jobs/160767882024/logs r2-geometry || fail r2_geometry
grep -E 'HARK_OLD_SPLIT_FAILURE .*"reason":"frame-deadline"' "$p/r2-geometry" >/dev/null || fail r2_geometry_reason
printf 'HARK_FIXED_R3_PRIOR_R2 run=51996912452 old_io_fail=2 old_geometry_fail=1 old_verdict_skipped=1 deploy_skipped=1 alias_write=0\n'
r3_run=51999689580
r3_trigger=83585c32497f87ad395f550c4ec3bd93b8f86a03
r3_control=b1e6674a6e55a6114da9fc201dc34910b836756c
r3_branch=ci/hark-demo-date-geometry-fixed-release-20261227-r3
r3_marker=ci/hark-demo-date-geometry-fixed-release-20261227-r3.request
read_api "runs/$r3_run" r3-run || fail r3_run
read_api "runs/$r3_run/attempts/1/jobs?per_page=100" r3-jobs || fail r3_jobs
curl -fsSL --proto '=https' --proto-redir '=https' --max-redirs 2 --retry 2 --max-time 25 -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' "https://api.github.com/repos/$repo/commits/$r3_trigger" >"$p/r3-commit" || fail r3_commit
jq -e --arg t "$r3_trigger" --arg c "$r3_control" --arg f "$r3_marker" '.sha==$t and (.parents|length)==1 and .parents[0].sha==$c and (.files|length)==1 and .files[0].filename==$f and .files[0].status=="added"' "$p/r3-commit" >/dev/null || fail r3_ancestry
jq -e --arg t "$r3_trigger" --arg b "$r3_branch" --arg r "$repo" --argjson id "$r3_run" '.id==$id and .head_sha==$t and .head_branch==$b and .repository.full_name==$r and .head_repository.full_name==$r and .event=="push" and .status=="completed" and .conclusion=="failure" and .run_attempt==1' "$p/r3-run" >/dev/null || fail r3_status
jq -e --argjson wanted '[{"id":160776750764,"name":"admission","conclusion":"success"},{"id":160776866327,"name":"old-static-chromium-1440-dark / arm","conclusion":"success"},{"id":160776866414,"name":"old-static-chromium-320-light / arm","conclusion":"success"},{"id":160776866416,"name":"old-static-chromium-1440-light / arm","conclusion":"success"},{"id":160776866421,"name":"old-static-chromium-390-light / arm","conclusion":"success"},{"id":160776866446,"name":"old-static-webkit-390-light / arm","conclusion":"success"},{"id":160776866475,"name":"old-static-chromium-390-dark / arm","conclusion":"success"},{"id":160776866489,"name":"old-static-chromium-ordinary / arm","conclusion":"success"},{"id":160776866506,"name":"old-static-webkit-ordinary / arm","conclusion":"success"},{"id":160776866540,"name":"old-static-chromium-global / arm","conclusion":"success"},{"id":160776866543,"name":"old-static-webkit-global / arm","conclusion":"success"},{"id":160776866568,"name":"old-static-webkit-390-dark / arm","conclusion":"success"},{"id":160776866607,"name":"old-static-webkit-320-light / arm","conclusion":"success"},{"id":160776866631,"name":"old-static-webkit-1440-dark / arm","conclusion":"failure"},{"id":160776866641,"name":"old-static-webkit-1440-light / arm","conclusion":"success"},{"id":160777761561,"name":"old_verdict","conclusion":"skipped"},{"id":160777761642,"name":"deploy-demo","conclusion":"skipped"}]' '
 .total_count==17 and (.jobs|length)==17 and
 ([.jobs[]|{id,name,conclusion}]|sort_by(.id))==($wanted|sort_by(.id)) and
 all(.jobs[];.status=="completed" and .run_attempt==1)
 ' "$p/r3-jobs" >/dev/null || fail r3_jobs_exact
read_api jobs/160776866631/logs r3-sterile || fail r3_sterile
python3 - "$p/r3-sterile" <<'PY' || fail r3_sterile_receipt
import json,sys
from pathlib import Path
s=Path(sys.argv[1]).read_text().splitlines()
def records(tag):
 return [json.loads(l.split(tag+' ',1)[1]) for l in s if tag+' {' in l]
drain=[l for l in s if l.endswith('HARK_OLD_IO_DRAIN action=syncfs device_count=1 result=pass retries=0')]
ready=records('HARK_HOST_READY');failed=records('HARK_OLD_SPLIT_FAILURE')
assert len(drain)==1 and len(ready)==2 and ready[0]['result']=='begin' and ready[1]['result']=='pass' and ready[1]['streak']==3 and ready[1]['prebrowser']==1
assert len(failed)==1 and failed[0]['engine']=='webkit' and failed[0]['arm']==failed[0]['physical']=='1440-dark' and failed[0]['rc']==1 and failed[0]['reason']=='unknown' and 'atomic' not in failed[0]
b=failed[0]['blank'];assert (b['width'],b['height'],b['count'],b['elapsed'],b['firstSix'])==(1440,900,16,495,172) and b['visible'] is True and b['focused'] is True and len(b['gaps'])==15 and b['gaps'][0]==114 and max(b['gaps'])==114
PY
printf 'HARK_FIXED_R4_PRIOR_R3 run=51999689580 old_arms=14 success=13 sterile_first_gap_ms=114 host_quiescence_pass=1 old_verdict_skipped=1 deploy_skipped=1 alias_write=0\n'
r4_run=52002587588
r4_trigger=2d8c4b9154ddfd93c5a5a473e58982eb27da8731
r4_control=32f7b7d55d33d94640ac8d20e10899eb95ea490a
r4_branch=ci/hark-demo-date-geometry-fixed-release-20261227-r4
r4_marker=ci/hark-demo-date-geometry-fixed-release-20261227-r4.request
read_api "runs/$r4_run" r4-run || fail r4_run
read_api "runs/$r4_run/attempts/1/jobs?per_page=100" r4-jobs || fail r4_jobs
curl -fsSL --proto '=https' --proto-redir '=https' --max-redirs 2 --retry 2 --max-time 25 -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' "https://api.github.com/repos/$repo/commits/$r4_trigger" >"$p/r4-commit" || fail r4_commit
jq -e --arg t "$r4_trigger" --arg c "$r4_control" --arg f "$r4_marker" '.sha==$t and (.parents|length)==1 and .parents[0].sha==$c and (.files|length)==1 and .files[0].filename==$f and .files[0].status=="added"' "$p/r4-commit" >/dev/null || fail r4_ancestry
jq -e --arg t "$r4_trigger" --arg b "$r4_branch" --arg r "$repo" --argjson id "$r4_run" '.id==$id and .head_sha==$t and .head_branch==$b and .repository.full_name==$r and .head_repository.full_name==$r and .event=="push" and .status=="completed" and .conclusion=="failure" and .run_attempt==1' "$p/r4-run" >/dev/null || fail r4_status
jq -e --argjson wanted '[{"id":160786094336,"name":"admission","conclusion":"success"},{"id":160786191412,"name":"old-static-chromium-390-light / arm","conclusion":"success"},{"id":160786191451,"name":"old-static-chromium-global / arm","conclusion":"success"},{"id":160786191456,"name":"old-static-chromium-1440-dark / arm","conclusion":"success"},{"id":160786191466,"name":"old-static-chromium-390-dark / arm","conclusion":"success"},{"id":160786191491,"name":"old-static-chromium-1440-light / arm","conclusion":"success"},{"id":160786191497,"name":"old-static-chromium-320-light / arm","conclusion":"success"},{"id":160786191549,"name":"old-static-chromium-ordinary / arm","conclusion":"success"},{"id":160786191580,"name":"old-static-webkit-global / arm","conclusion":"success"},{"id":160786191616,"name":"old-static-webkit-1440-light / arm","conclusion":"failure"},{"id":160786191629,"name":"old-static-webkit-320-light / arm","conclusion":"success"},{"id":160786191644,"name":"old-static-webkit-390-light / arm","conclusion":"success"},{"id":160786191678,"name":"old-static-webkit-1440-dark / arm","conclusion":"success"},{"id":160786191685,"name":"old-static-webkit-ordinary / arm","conclusion":"success"},{"id":160786191738,"name":"old-static-webkit-390-dark / arm","conclusion":"failure"},{"id":160787046282,"name":"deploy-demo","conclusion":"skipped"},{"id":160787046566,"name":"old_verdict","conclusion":"skipped"}]' '
 .total_count==17 and (.jobs|length)==17 and
 ([.jobs[]|{id,name,conclusion}]|sort_by(.id))==($wanted|sort_by(.id)) and
 all(.jobs[];.status=="completed" and .run_attempt==1)
 ' "$p/r4-jobs" >/dev/null || fail r4_jobs_exact
read_api jobs/160786191616/logs r4-1440-light || fail r4_1440_light
read_api jobs/160786191738/logs r4-390-dark || fail r4_390_dark
python3 - "$p/r4-1440-light" "$p/r4-390-dark" <<'PY' || fail r4_old_startup
import json,sys
from pathlib import Path
for path,arm,w,h,n,ms,reason in [(sys.argv[1],'1440-light',1440,900,5,2500,'deadline'),(sys.argv[2],'390-dark',390,844,2,2502,'frame-deadline')]:
 s=Path(path).read_text().splitlines()
 def rows(tag):return [json.loads(l.split(tag+' ',1)[1]) for l in s if tag+' {' in l]
 host=rows('HARK_HOST_READY');warm=rows('HARK_OLD_PROFILE_PREWARM_RECEIPT');failed=rows('HARK_OLD_SPLIT_FAILURE')
 assert len(host)==2 and host[0]['result']=='begin' and host[1]['result']=='pass' and host[1]['streak']==3
 assert len(warm)==2 and warm[0]=={'engine':'webkit','arm':'global','observed':0,'expected':0,'formal_rc':0,'selection':0} and warm[1]=={'engine':'webkit','arm':arm,'observed':1,'expected':1,'formal_rc':1,'selection':0}
 assert len(failed)==1 and failed[0]['engine']=='webkit' and failed[0]['arm']==failed[0]['physical']==arm and failed[0]['rc']==1 and failed[0]['reason']==reason
 a=failed[0]['atomic'];b=failed[0]['blank'];assert a['readyMs']==ms and a['readyFrames']==n and a['maxCount']==1 and a['nodeChanges']==0 and all(a['card'][k] is True for k in ('loaded','fadeDone','identity','portal','aligned')) and a['card']['opacity']==1
 assert b['width']==w and b['height']==h and b['visible'] is True and b['focused'] is True and max(b['gaps'])<=100
PY
printf 'HARK_IMMUTABLE_STAGE_R5_PRIOR_R4 run=52002587588 old_arms=14 success=12 startup_aligned_late=2 old_verdict_skipped=1 deploy_skipped=1 prior_alias_write=0\n'
printf 'HARK_IMMUTABLE_STAGE_R5_ADMISSION result=pass accepted_run=%s source=de8a5faba80e11a6c713b44f7e5b1cfab2129603 manifest=de9221699e8b592e23cb4bdabcc37af5b14e104e75833e2f1f44cf9768f63fcd index=a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47 wire=b92d63cbb93eac700b6615e9ca9a7ae6cb482155502e46fa39712386ced77f05\n' "$accepted_run"
