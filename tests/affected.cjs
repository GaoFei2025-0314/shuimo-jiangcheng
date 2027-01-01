// L2 测试：按本分支改动的文件挑出相关的浏览器测试，只用 Chromium 跑。
// 用法：npm run test:affected [-- --base <ref>] [-- --dry-run] [-- 其余参数传给 playwright]
// 共享内核或未登记的源码改动会跑全部浏览器测试；只改文档或离线工具时跳过浏览器。
const { execFileSync, spawnSync } = require('node:child_process');
const path = require('node:path');

const ALL = 'all';
const SPECS = ['art-direction', 'far-hills', 'gallery', 'interaction', 'landmark-grounds', 'layout', 'loading', 'model-budget',
  'overlays', 'recovery', 'seasons-walks', 'street-blocks', 'variety', 'visual-study'];
const MODELS = ['visual-study', 'model-budget', 'landmark-grounds', 'art-direction', 'gallery'];
const STREETS = ['street-blocks', 'visual-study', 'model-budget'];
const UI = ['interaction', 'layout', 'overlays', 'recovery'];

// 自上而下匹配，命中第一条即止。
const RULES = [
  [/^tests\/browser\/([a-z-]+)\.spec\.cjs$/, m => [m[1]]],
  [/^tests\/browser\/art-metrics\.cjs$/, ['art-direction', 'gallery']],
  [/^(tests\/browser\/fixtures\.cjs|tests\/server\.cjs|playwright\.config\.cjs|build\.sh|package(-lock)?\.json)$/, ALL],
  [/^src\/(01-core\.js|03-terrain\.js|geodata\.gen\.js)$/, ALL],
  [/^tools\/geodata\//, ALL],
  [/^src\/00-shell\.html$/, [...UI, 'loading', 'seasons-walks', 'gallery']],
  [/^src\/00-boot\.js$/, ['loading', 'recovery', 'gallery']],
  [/^src\/gallery\.js$/, ['gallery']],
  [/^src\/(02-landmarks\.js|architecture[-.].*)$/, MODELS],
  [/^tools\/blender\/(trees\.py|neighborhood\.py)$/, ['variety', 'model-budget', 'visual-study']],
  [/^tools\/blender\/(streets\.py|streetgeo\.py|capture-core\.cjs)$/, STREETS],
  [/^tools\/blender\/(tower_park\.py)$/, ['landmark-grounds', 'visual-study']],
  [/^tools\/blender\//, MODELS],
  [/^tools\/fonts\/glyphs\.py$/, MODELS],
  [/^tools\/fonts\//, ['recovery', 'loading']],
  [/^src\/(vegetation\.gen\.js|04-planting\.js)$/, ['variety', 'model-budget', 'visual-study']],
  [/^src\/(04-streets\.js|streets\.gen\.js)$/, STREETS],
  [/^src\/(04-bridge-roads\.js|04-districts\.js)$/, ['visual-study', 'landmark-grounds', 'street-blocks', 'model-budget', 'variety']],
  [/^src\/(04-landmark-grounds\.js|04-tower-park\.js)$/, ['landmark-grounds', 'visual-study']],
  [/^src\/04-(atlas|(gude|campus|station|chu|transit|hankou|expo|eastlake)-grounds)\.js$/, [...MODELS, 'overlays', 'street-blocks', 'variety']],
  [/^src\/04-scene\.js$/, ['visual-study', 'landmark-grounds', 'street-blocks', 'overlays', 'art-direction']],
  [/^src\/05-far-hills\.js$/, ['far-hills', 'seasons-walks']],
  [/^src\/05-seasons\.js$/, ['seasons-walks', 'interaction', 'art-direction']],
  [/^src\/05-layout\.js$/, ['layout', 'overlays', 'far-hills', 'visual-study', 'seasons-walks']],
  [/^src\/05-overlays\.js$/, ['overlays', 'layout', 'gallery']],
  [/^src\/05-runtime\.js$/, [...UI, 'visual-study', 'art-direction', 'seasons-walks', 'gallery']],
  [/^src\/06-audio\.js$/, ['interaction', 'recovery']],
  [/^assets\/fonts\//, ['recovery', 'loading']],
  [/^assets\//, ['visual-study', 'variety']],
  // 只影响 L1 或不进页面的文件。
  [/^(docs\/|tests\/python\/|tests\/[^/]+\.test\.cjs$|tests\/affected\.cjs$|tests\/live-smoke\.cjs$|README\.md$|\.claude\/|\.gitignore$|tools\/blender\/architecture_codec\.py$)/, []],
  [/^(src|tools|assets)\//, ALL],
];

function selectSpecs(files) {
  const picked = new Set(), reasons = [];
  for (const file of files) {
    const rule = RULES.find(([pattern]) => pattern.test(file));
    let specs = rule ? rule[1] : [];
    if (typeof specs === 'function') specs = specs(file.match(rule[0]));
    if (specs === ALL) return { specs: SPECS.slice(), all: true, reasons: [[file, ALL]] };
    specs.forEach(spec => picked.add(spec));
    reasons.push([file, specs.length ? specs.join(', ') : '-']);
  }
  return { specs: SPECS.filter(spec => picked.has(spec)), all: false, reasons };
}

function changedFiles(base) {
  const git = (...args) => execFileSync('git', args, { encoding: 'utf8' }).split('\n').filter(Boolean);
  const from = git('merge-base', base, 'HEAD')[0];
  return [...new Set([
    ...git('diff', '--name-only', from, 'HEAD'),
    ...git('diff', '--name-only', 'HEAD'),
    ...git('ls-files', '--others', '--exclude-standard'),
  ])].filter(file => file !== 'node_modules').sort();
}

function main(argv) {
  let base = 'origin/master', dryRun = false;
  const passThrough = [];
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === '--base') base = argv[++i];
    else if (argv[i] === '--dry-run') dryRun = true;
    else passThrough.push(argv[i]);
  }
  const files = changedFiles(base);
  const { specs, all, reasons } = selectSpecs(files);
  console.log(`相对 ${base} 改动 ${files.length} 个文件：`);
  for (const [file, why] of reasons) console.log(`  ${file} → ${why === ALL ? '全部浏览器测试' : why}`);
  console.log(specs.length ? `浏览器测试（Chromium）：${all ? '全部' : specs.join('、')}` : '无需浏览器测试');
  if (dryRun) return 0;
  const run = (cmd, args) => spawnSync(cmd, args, { stdio: 'inherit', cwd: path.join(__dirname, '..') }).status;
  for (const script of ['test:build', 'test:python']) {
    const status = run('npm', ['run', script]);
    if (status) return status;
  }
  if (!specs.length) return 0;
  const targets = all ? [] : specs.map(spec => `tests/browser/${spec}.spec.cjs`);
  // --project takes several values, so bind it with '=' or the spec paths become project names.
  return run('npx', ['playwright', 'test', '--project=chromium', ...targets, ...passThrough]);
}

module.exports = { selectSpecs, SPECS, ALL };
if (require.main === module) process.exitCode = main(process.argv.slice(2));
