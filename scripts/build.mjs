import { execFileSync } from 'node:child_process';
import { copyFileSync, mkdirSync, readFileSync, readdirSync, statSync, unlinkSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

process.chdir(fileURLToPath(new URL('../', import.meta.url)));

const sources = readdirSync('translations').filter(name => name.endsWith('.json')).sort();
if (!sources.length) {
  throw new Error('No translations found');
}

const english = new Intl.DisplayNames('en', { type: 'language' });
const dateFormat = new Intl.DateTimeFormat('en', { dateStyle: 'medium', timeZone: 'UTC' });
const reference = JSON.parse(readFileSync('reference.json', 'utf8'));

function buildLanguage(source) {
  const tag = source.slice(0, -'.json'.length);
  const path = `translations/${source}`;
  const filename = `${tag}.markeditlang`;
  execFileSync('python3', ['scripts/pack.py', path, '-o', `site/${filename}`], { stdio: 'inherit' });

  const name = new Intl.DisplayNames(tag, { type: 'language' }).of(tag);
  const nativeName = name[0].toLocaleUpperCase(tag) + name.slice(1);
  const englishName = english.of(tag);
  const updated = execFileSync('git', ['log', '-1', '--format=%cs', '--', path], { encoding: 'utf8' }).trim();
  const translation = JSON.parse(readFileSync(path, 'utf8'));
  const partial = ['labels', 'menu'].some(key => Object.keys(translation[key]).length < Object.keys(reference[key]).length);
  const size = Math.ceil(statSync(`site/${filename}`).size / 1024);

  const details = [
    englishName !== nativeName ? englishName : '',
    partial ? 'Partial translation' : '',
    updated ? `Updated <time datetime="${updated}">${dateFormat.format(new Date(updated))}</time>` : '',
    `${size} KB`,
  ].filter(Boolean).join(' · ');

  return {
    englishName,
    filename,
    html: `<li id="${tag}">
        <div class="language">
          <h2><bdi lang="${tag}">${nativeName}</bdi> <code>${tag}</code></h2>
          <div class="details">${details}</div>
        </div>
        <a class="download" href="./${filename}" download aria-label="Download ${englishName}">
          <svg width="16" height="16" aria-hidden="true"><use href="#download-icon"/></svg>
          Download
        </a>
      </li>`,
  };
}

mkdirSync('site', { recursive: true });
const languages = sources.map(buildLanguage).sort((a, b) => a.englishName.localeCompare(b.englishName, 'en'));
const files = new Set(languages.map(language => language.filename));
for (const name of readdirSync('site')) {
  if (name.endsWith('.markeditlang') && !files.has(name)) {
    unlinkSync(`site/${name}`);
  }
}

const template = readFileSync('scripts/site/index.html', 'utf8');
const rows = languages.map(language => language.html).join('\n      ');
writeFileSync('site/index.html', template.replace('{{LANGUAGES}}', () => rows));
copyFileSync('scripts/site/index.css', 'site/index.css');
copyFileSync('scripts/site/icon.png', 'site/icon.png');
