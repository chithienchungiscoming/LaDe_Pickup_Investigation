// Pure configuration tests. No browser, Power BI server or external network used.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const path = require('node:path');
const code = fs.readFileSync(path.join(__dirname, '../assets/report.js'), 'utf8');
function run(url, repositoryUrl='', hostname='example.github.io', pathname='/lade/dashboard/index.html') {
  const nodes = {};
  const links=[{href:'../README.md'}];
  function node(id) {
    return nodes[id] ||= {hidden: id !== 'report-fallback', addEventListener(event, fn) { this.handler = fn; }, replaceChildren(frame) {this.frame=frame;}};
  }
  vm.runInNewContext(code, {window:{LADE_CONFIG:{powerBiEmbedUrl:url,repositoryUrl}}, URL,
    location:{hostname, pathname},
    document:{getElementById:node,createElement:()=>({focus(){}}),querySelectorAll:()=>links}});
  return {nodes,node,links};
}
const actual={window:{}};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,'../site-config.js'),'utf8'),actual);
for (const key of ['powerBiEmbedUrl','repositoryUrl']) assert.equal(typeof actual.window.LADE_CONFIG[key],'string');
const config=actual.window.LADE_CONFIG;
if (config.powerBiEmbedUrl) assert.equal(run(config.powerBiEmbedUrl).node('embed-controls').hidden,false,'Configured report URL is invalid');
if (config.repositoryUrl) assert.notEqual(run('',config.repositoryUrl,'localhost').links[0].href,'../README.md','Configured repository URL is invalid');
assert.equal(run('').links[0].href,'https://github.com/example/lade');
assert.equal(run('','','example.github.io','/dashboard/').links[0].href,'https://github.com/example/example.github.io');
assert.equal(run('','https://github.com/owner/repo','custom.example').links[0].href,'https://github.com/owner/repo');
assert.equal(run('','https://user:password@github.com/owner/repo','localhost').links[0].href,'../README.md');
for (const value of ['', 'not a url', 'https://example.com/view?r=test','https://app.powerbi.com/groups/test','http://app.powerbi.com/view?r=test','https://app.powerbi.com:444/view?r=test','https://user:pass@app.powerbi.com/view?r=test','https://app.powerbi.com/view?r=%20','https://app.powerbi.com/view','https://app.powerbi.com.evil.example/view?r=test']) {
  const {node}=run(value); assert.equal(node('report-fallback').hidden,false); assert.equal(node('embed-controls').hidden,true);
}
const {node}=run('https://app.powerbi.com/view?r=LOCAL_TEST_ONLY');
assert.equal(node('report-fallback').hidden,true);
assert.equal(node('embed-controls').hidden,false);
node('load-report').handler();
assert.equal(node('report-host').frame.src,'https://app.powerbi.com/view?r=LOCAL_TEST_ONLY');
assert.equal(node('embed-controls').hidden,true);
console.log('PASS | Optional embed configuration and fallback logic; live report not tested');
