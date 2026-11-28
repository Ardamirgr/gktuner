// Execute the dashboard's actual request/status handlers without hardware.
const fs = require('fs');
const vm = require('vm');
const assert = require('assert');
const elements = new Map();
function element(id) {
  if (!elements.has(id)) elements.set(id, {
    innerHTML: '', textContent: '', value: '', style: {}, parentElement: {style: {}}, children: [],
    classList: { toggle() {} }, setAttribute() {},
    append(item) { this.children.push(item); }
  });
  return elements.get(id);
}
const sandbox = {
  document: { getElementById: element, querySelectorAll: selector => selector.startsWith('#settings') ? [element('kline_port')] : [], createElement: () => ({}) },
  window: { addEventListener() {} }, qt: { webChannelTransport: {} }, QWebChannel: function() {},
  performance: { now: () => 1000 }, setTimeout() {}, requestAnimationFrame() {},
  console, assert
};
vm.createContext(sandbox);
vm.runInContext(fs.readFileSync('gktuner/logger_web/app.js', 'utf8'), sandbox);
vm.runInContext(`
  updateCapacity=()=>{};updateMetrics=()=>{};scheduleDraw=()=>{};
  let notice='';showNotice=value=>notice=value;
  state.source='live';state.status='recording';state.dataMode='record';state.followLive=false;
  nativeBridge={request:(path,body,callback)=>callback(JSON.stringify({state:'error',error:'Adapter failed',count:2,mode:'record'}))};
  (async()=>{
    const result=await api('/api/status');
    assert.equal(result.state,'error');
    updateStatus(result);
    assert.equal(state.status,'error');
    assert.equal(state.captureSavePending,true);
    assert.equal(notice,'Adapter failed');
    assert.ok($('capture-button').innerHTML.includes('Start CSV log'));
    assert.equal($('kline_port').disabled,false);
    nativeBridge.request=(path,body,callback)=>callback(JSON.stringify({error:'Invalid request'}));
    await assert.rejects(api('/bad'),/Invalid request/);
    populatePorts([{port:'COM3',description:'USB serial'},{port:'COM5',description:'KKL'}]);
    assert.equal($('kline_port').children[1].value,'COM3');
    assert.equal($('kline_port').children[2].textContent,'COM5 - KKL');
    return {passed:true,checks:['error status unlocks controls','request failures still reject','completed record requests save','real serial dropdown']};
  })()
`, sandbox).then(result => console.log(JSON.stringify(result))).catch(error => {console.error(error);process.exitCode=1;});
