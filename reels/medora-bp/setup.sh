#!/bin/bash
# Blender 4.2 + MPFB + MakeHuman CC0 assets + Raju + Z-Anatomy FBX on a GitHub runner. Leaves /tmp/blender/blender, /tmp/out/raju.blend, /tmp/za
set +e
W=$(pwd)
sudo apt-get update -qq >/dev/null; sudo apt-get install -y -qq libxi6 libxkbcommon0 libegl1 libgl1 libsm6 libxrender1 libxxf86vm1 >/dev/null
curl -sSL https://download.blender.org/release/Blender4.2/blender-4.2.5-linux-x64.tar.xz | tar xJ -C /tmp && mv /tmp/blender-4.2.5-linux-x64 /tmp/blender
B=/tmp/blender/blender
git clone -q --depth 1 https://github.com/makehumancommunity/mpfb2 /tmp/mpfb2 && (cd /tmp/mpfb2/src && zip -q -r /tmp/mpfb.zip mpfb)
$B -b --command extension install-file -r user_default -e /tmp/mpfb.zip >/dev/null 2>&1
mkdir -p /tmp/packs /tmp/out
curl -sSL -m 900 -o /tmp/packs/system_assets.zip https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip
$B -b --python reels/medora-bp/mk_raju.py 2>&1 | grep -E "PACK" | head -3
CPU=1 RAJU_OUT=/tmp/out/raju.blend SHOTS=/tmp/out $B -b --python reels/follow-the-salt/raju_make.py 2>&1 | grep -E "CLOTHES USED|FAIL|DONE" | head
GIT_LFS_SKIP_SMUDGE=1 git clone -q --depth 1 https://github.com/LluisV/z-anatomy /tmp/za && (cd /tmp/za && git lfs pull -I "Resources/Models/FBX/*" >/dev/null 2>&1)
ls -la /tmp/out/raju.blend /tmp/za/Resources/Models/FBX | head -4
