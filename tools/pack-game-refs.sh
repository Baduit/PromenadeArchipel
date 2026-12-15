#!/usr/bin/env bash
# Packs the game DLLs the mod compiles against into mod/game-refs.tar.gz.gpg, for CI.
#
# The DLLs are first turned into reference assemblies (types and member signatures only,
# no method bodies) with JetBrains Refasmer, then tarred and encrypted with a passphrase.
# CI decrypts them with the GAME_REFS_PASSPHRASE repository secret.
#
# Run it from Git Bash (Windows) or any bash with dotnet, gpg and tar:
#   GAME_REFS_PASSPHRASE='...' tools/pack-game-refs.sh ["C:/Program Files (x86)/Steam/steamapps/common/Promenade"]
# Re-run it whenever the game updates or the mod starts referencing a new game DLL
# (keep REFS in step with the <Reference> items in mod/APPromenade/APPromenade.csproj).
set -euo pipefail

GAME_DIR="${1:-C:/Program Files (x86)/Steam/steamapps/common/Promenade}"
MANAGED="$GAME_DIR/Promenade_Data/Managed"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/mod/game-refs.tar.gz.gpg"

REFS=(
  Assembly-CSharp.dll
  UnityEngine.dll
  UnityEngine.CoreModule.dll
  UnityEngine.IMGUIModule.dll
  UnityEngine.TextRenderingModule.dll
  UnityEngine.AnimationModule.dll
  UnityEngine.Physics2DModule.dll
  UnityEngine.InputLegacyModule.dll
  Unity.InputSystem.dll
  Newtonsoft.Json.dll
)

if [ -z "${GAME_REFS_PASSPHRASE:-}" ]; then
  echo "Set GAME_REFS_PASSPHRASE to the passphrase stored in the repository secret of the same name." >&2
  exit 1
fi
[ -d "$MANAGED" ] || { echo "No game found at $GAME_DIR" >&2; exit 1; }

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

echo "Installing Refasmer..."
dotnet tool install JetBrains.Refasmer.CliTool --tool-path "$WORK/tools" >/dev/null
REFASMER="$WORK/tools/refasmer"

# Same layout as a game install, so the build can point GameDir at it.
STUBS="$WORK/Promenade/Promenade_Data/Managed"
mkdir -p "$STUBS"

echo "Stripping method bodies..."
INPUTS=()
for dll in "${REFS[@]}"; do INPUTS+=("$MANAGED/$dll"); done
# --all keeps non-public members too: the mod publicizes Assembly-CSharp and uses private fields.
"$REFASMER" --all -O "$STUBS" "${INPUTS[@]}"

echo "Checking the mod builds against the stubs..."
dotnet build "$ROOT/mod/APPromenade" -c Release "-p:GameDir=$WORK/Promenade" -o "$WORK/build" -nologo -v q

echo "Encrypting..."
tar -czf "$WORK/game-refs.tar.gz" -C "$STUBS" "${REFS[@]}"
gpg --batch --yes --pinentry-mode loopback --symmetric --cipher-algo AES256 \
    --passphrase "$GAME_REFS_PASSPHRASE" --output "$OUT" "$WORK/game-refs.tar.gz"

echo "Wrote $OUT"
