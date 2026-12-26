import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';
import {runInNewContext} from 'node:vm';

test('V switches looks after scrubbing, leaving slider keys and typing alone',()=>{
    const source=readFileSync(new URL('./viewer.js',import.meta.url),'utf8');
    const clock={matches:()=>true,value:3}, buttons=['vanilla','enhanced'].map(look=>({
        dataset:{look},setAttribute(name,value){ this[name]=String(value); }
    }));
    const controls={clock,looks:{children:buttons},message:{}}, scene=map=>map;
    const context={window:{},$:id=>controls[id],map:{},look:'vanilla',props:{vanilla:{scene},enhanced:{scene}},
        camera:{level:2,zoom:3},fight:{playing:false,time:clock.value},dress(){},gpu:{setMap(){}},keepPlace(){},draw(){}};
    runInNewContext(source.match(/function chooseLook\([^]*?\n}/)[0]+'\n'+source.match(/window.onkeydown = [^]*?\n};/)[0],context);
    const press=options=>context.window.onkeydown({target:clock,key:'v',...options});
    press();
    assert.equal(buttons[1]['aria-pressed'],'true');
    for (const options of [{key:'ArrowUp'},{target:{matches:()=>true}},{ctrlKey:true},{metaKey:true},{altKey:true},{shiftKey:true}]) press(options);
    assert.equal(context.look,'enhanced');
    press();
    assert.equal(buttons[0]['aria-pressed'],'true');
    assert.deepEqual(context.camera,{level:2,zoom:3});
    assert.deepEqual(context.fight,{playing:false,time:3});
});
