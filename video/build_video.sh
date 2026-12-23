#!/usr/bin/env bash
# SentinelVault demo video builder (ffmpeg-only, run on external machine/Daytona).
# Output: sentinelvault-demo.mp4 (1280x720, ~98s, silent AAC track)
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p slides segs
FONT="$(find /usr/share/fonts -name 'DejaVuSans-Bold.ttf' 2>/dev/null | head -1)"
[ -n "$FONT" ] || FONT="$(find /usr/share/fonts -name '*.ttf' 2>/dev/null | head -1)"
echo "font=$FONT"

cat > slides/01.txt <<'EOF'
SentinelVault
a trusted agent that verifies without seeing

Terminal 3 Build+Scale Agent Micro Grant
@terminal3io
EOF
cat > slides/02.txt <<'EOF'
The problem

To verify an invoice, freelancers hand AI agents
their tax ID and bank account.
Today the agent sees - and can leak - every value.
EOF
cat > slides/03.txt <<'EOF'
Own DID, sealed vault

owner DID : did:t3n:local:93d7f79a...
agent DID : did:t3n:local:25715aa7... (its own identity)

[1] Owner sealed invoice-2026-12
    (tax_id, bank_account, amount, client)
    Values are never stored in plaintext.
EOF
cat > slides/04.txt <<'EOF'
Denied by default

[2] Check BEFORE delegation -> DENIED
    Forbidden (function_not_delegated)

Authentication is not authorization.
Exactly like T3N member delegation.
EOF
cat > slides/05.txt <<'EOF'
One read-only function, zero egress

[3] Owner delegated: function=check, read-only scope
    docs/invoice-2026-12/*, allowed_hosts=[], 30 days

[4] Agent check -> complete: true, expired: false,
    amount matches: true, values_exposed: false
    Wrong amount guess -> false (value still hidden)
EOF
cat > slides/06.txt <<'EOF'
Attacks fail, revoke is instant

[5] Egress attempt -> DENIED: egress_denied
[6] Out-of-scope doc -> DENIED: scope_not_granted
[7] After revoke -> DENIED: function_not_delegated

[8] Audit chain valid: True (10 entries,
    no private values logged)
EOF
cat > slides/07.txt <<'EOF'
Honest status, real traction path

Local harness runs today: demo + 6/6 tests PASS.
t3-live.mjs provisions the same flow on Terminal 3
(@terminal3/t3n-sdk): org -> agent DID -> fund ->
updateMemberDelegation. Each owner DID and
agent-paid check = measurable traction.

github.com/garrs27/sentinelvault
SentinelVault - trusted agents for private data.
EOF

i=0
for f in slides/0*.txt; do
  i=$((i+1))
  ffmpeg -y -v error -f lavfi -i "color=c=0x0b1020:s=1280x720:r=30:d=14" \
    -vf "drawtext=fontfile=$FONT:textfile=$f:fontcolor=white:fontsize=34:line_spacing=14:x=(w-text_w)/2:y=(h-text_h)/2" \
    -c:v libx264 -preset veryfast -crf 23 -pix_fmt yuv420p "segs/seg$i.mp4"
  echo "file 'segs/seg$i.mp4'" >> concat.txt
done
ffmpeg -y -v error -f concat -safe 0 -i concat.txt \
  -f lavfi -i "anullsrc=channel_layout=stereo:sample_rate=44100" \
  -c:v copy -c:a aac -shortest sentinelvault-demo.mp4
ffprobe -v error -show_entries format=duration,size -of default=noprint_wrappers=1 sentinelvault-demo.mp4
echo VIDEO_OK
