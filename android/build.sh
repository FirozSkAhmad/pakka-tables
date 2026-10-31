#!/usr/bin/env bash
# Builds Pakka Tables into a signed APK without Gradle.
# Needs: JDK 17, Android build-tools 34, Android platform 34 (android.jar), Python 3.
# Point TOOLS at the folder holding jdk-17*/, android-14/ (build-tools) and android-34/ (platform).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
TOOLS="${TOOLS:?set TOOLS to the folder with jdk-17*, android-14 and android-34}"
JAVA_HOME="$(ls -d "$TOOLS"/jdk-17* | head -1)"
BT="$TOOLS/android-14"
ANDROID_JAR="$TOOLS/android-34/android.jar"
export JAVA_HOME PATH="$(cygpath -u "$JAVA_HOME")/bin:$PATH"

OUT="$ROOT/build"
DIST="$ROOT/dist"
rm -rf "$OUT" && mkdir -p "$OUT/compiled" "$OUT/gen" "$OUT/classes" "$DIST"

echo "1/7  Preparing the web page"
python "$ROOT/make_page.py" "$ROOT/../pakka-tables.html" "$ROOT/app/assets/index.html"

echo "2/7  Compiling resources"
"$BT/aapt2.exe" compile --dir "$ROOT/res" -o "$OUT/compiled/res.zip"

echo "3/7  Linking manifest, resources and assets"
"$BT/aapt2.exe" link -o "$OUT/unsigned.apk" -I "$ANDROID_JAR" \
  --manifest "$ROOT/AndroidManifest.xml" -A "$ROOT/app/assets" \
  --java "$OUT/gen" "$OUT/compiled/res.zip"

echo "4/7  Compiling Java"
"$JAVA_HOME/bin/javac.exe" -source 8 -target 8 -Xlint:-options -encoding UTF-8 \
  -bootclasspath "$ANDROID_JAR" -classpath "$ANDROID_JAR" -d "$OUT/classes" \
  "$ROOT/src/app/pakka/tables/MainActivity.java" "$OUT/gen/app/pakka/tables/R.java"

echo "5/7  Converting to Android bytecode"
mapfile -t CLASSES < <(find "$OUT/classes" -name '*.class')
# d8 and apksigner run straight from their jars: the .bat wrappers fail when the path has a space
JAVA="$JAVA_HOME/bin/java.exe"
"$JAVA" -Xmx1024M -cp "$BT/lib/d8.jar" com.android.tools.r8.D8 --release --min-api 24 --lib "$ANDROID_JAR" --output "$OUT" "${CLASSES[@]}"
python - "$OUT/unsigned.apk" "$OUT/classes.dex" <<'PY'
import sys, zipfile
with zipfile.ZipFile(sys.argv[1], "a", zipfile.ZIP_DEFLATED) as z:
    z.write(sys.argv[2], "classes.dex")
PY

echo "6/7  Aligning"
"$BT/zipalign.exe" -p -f 4 "$OUT/unsigned.apk" "$OUT/aligned.apk"

echo "7/7  Signing"
KS="$ROOT/pakka-release.keystore"
PROPS="$ROOT/keystore.properties"
if [ ! -f "$KS" ]; then
  PW="$(python -c 'import secrets; print(secrets.token_urlsafe(18))')"
  printf 'storeFile=pakka-release.keystore\nkeyAlias=pakka\nstorePassword=%s\n' "$PW" > "$PROPS"
  "$JAVA_HOME/bin/keytool.exe" -genkeypair -keystore "$KS" -alias pakka -keyalg RSA -keysize 2048 -validity 10000 \
    -storepass "$PW" -keypass "$PW" -dname "CN=Pakka Tables" >/dev/null 2>&1
fi
PW="$(sed -n 's/^storePassword=//p' "$PROPS")"
"$JAVA" -jar "$BT/lib/apksigner.jar" sign --ks "$KS" --ks-key-alias pakka --ks-pass "pass:$PW" --key-pass "pass:$PW" \
  --out "$DIST/PakkaTables.apk" "$OUT/aligned.apk"
"$JAVA" -jar "$BT/lib/apksigner.jar" verify --verbose "$DIST/PakkaTables.apk" | head -5

ls -la "$DIST/PakkaTables.apk"
