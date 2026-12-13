// npm install --prefix F:\ColdBlood\Tools\gltf-check --ignore-scripts gltf-validator
const fs = require('node:fs');
const path = require('node:path');
const validator = require(require.resolve('gltf-validator', {paths: [process.argv[3] || __dirname]}));

async function main(root) {
    let count = 0;
    for (const dir of fs.readdirSync(root, {withFileTypes: true})) {
        if (!dir.isDirectory()) continue;
        const suffixes = process.argv.includes('--visual-only') ? ['.glb'] : ['.glb', '_collision.glb'];
        for (const suffix of suffixes) {
            const file = path.join(root, dir.name, dir.name + suffix);
            const report = await validator.validateBytes(fs.readFileSync(file), {
                maxIssues: 200000, ignoredIssues: ['UNUSED_OBJECT']
            });
            const {numErrors, numWarnings, numInfos, messages} = report.issues;
            const codes = {};
            for (const m of messages) codes[m.code] = (codes[m.code] || 0) + 1;
            const result = {version: report.validatorVersion, numErrors, numWarnings, numInfos,
                            codes, examples: messages.filter(m => m.severity < 2).slice(0, 5)};
            fs.writeFileSync(file + '.check.json', JSON.stringify(result, null, 2));
            if (numErrors || numWarnings) {
                console.error(file, codes);
                process.exitCode = 1;
            }
            count++;
        }
    }
    if (!count) throw Error('Нет карт для проверки');
    console.log('Проверено GLB:', count);
}
main(process.argv[2]).catch(error => { console.error(error); process.exitCode = 1; });
