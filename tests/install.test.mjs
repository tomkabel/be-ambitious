import assert from 'node:assert/strict'
import { existsSync, readFileSync, readdirSync } from 'node:fs'
import { join } from 'node:path'
import { test } from 'node:test'

const read = path => readFileSync(new URL('../' + path, import.meta.url), 'utf8')
const pkg = JSON.parse(read('package.json'))
const market = JSON.parse(read('.claude-plugin/marketplace.json'))

test('Claude and Pi resolve the same single, self-contained skill', () => {
  const [entry] = market.plugins
  assert.equal(market.plugins.length, 1)
  const plugin = JSON.parse(read(entry.source + '/.claude-plugin/plugin.json'))
  assert.equal(plugin.version, pkg.version)
  assert.equal(plugin.license, 'MIT')
  assert.equal(pkg.license, plugin.license)
  assert.equal(pkg.private, true)
  assert.deepEqual(pkg.pi, { skills: [entry.source] })
  assert.deepEqual(plugin.skills, ['./' + pkg.name])
  assert.equal(entry.name, pkg.name)
  assert.equal(plugin.name, pkg.name)
  assert.equal(market.name, pkg.name)
  const dir = new URL('../' + entry.source + '/', import.meta.url)
  const files = readdirSync(dir, { recursive: true }).filter(f => f.endsWith('SKILL.md'))
  assert.deepEqual(files, [join(pkg.name, 'SKILL.md')])
  assert.equal(existsSync(new URL('../SKILL.md', import.meta.url)), false)
  const skill = read(entry.source + '/' + pkg.name + '/SKILL.md')
  assert.equal(skill.match(/^name: (.+)$/m)?.[1], pkg.name)
})

test('quick start points to the packaged skill for all four hosts', () => {
  const readme = read('README.md')
  const name = pkg.name
  const repo = 'tomkabel/' + name
  for (const command of [
    'claude plugin marketplace add ' + repo,
    'claude plugin install ' + name + '@' + market.name,
    'add ' + repo + ' --skill ' + name + ' --agent codex --project --copy',
    'pi install git:github.com/' + repo,
    'hermes skills install ' + repo + '/skills/' + name,
  ]) assert.ok(readme.includes(command), command)
})
