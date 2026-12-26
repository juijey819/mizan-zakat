#!/usr/bin/env bash
# Run from release root. Usage: bash tools/retest.sh source.owl /path/to/Protege-5.2.0
set -euo pipefail
source_owl="$(realpath "$1")"
protege="$(realpath "$2")"
plugin="$protege/plugins/com.clarkparsia.protege.plugin.pellet.jar"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
echo "eece39453d69ee12c23bb463882dff72471869a7bcb6374f89d992b82d044f25  $plugin" | sha256sum -c -
unzip -q "$plugin" 'lib/*.jar' -d "$work"
unzip -q "$protege/bundles/owlapi-osgidistribution.jar" 'lib/*.jar' -d "$work/owl"
cp -r tools "$work/"
mkdir "$work/evaluation"
cd "$work"
python tools/prepare.py "$source_owl"
cmp ontology/zakat-integrated.owl "$OLDPWD/ontology/zakat-integrated.owl"
cmp ontology/zakat-integrated-test.owl "$OLDPWD/ontology/zakat-integrated-test.owl"
python tools/audit.py fixtures
cp_jars=".:$protege/bundles/*:owl/lib/*:lib/*"
javac -cp "$cp_jars" tools/Verify.java -d .
run_verify(){
 "$protege/jre/bin/java" -Xmx1600m -cp "$cp_jars" Verify "$source_owl" "$@" | grep -E '^AUDIT|^ISOLATION|^RESULT'
}
run_verify
run_verify fixtures/probes.owl fixtures/queries.txt
