// From models/source/desks.py. The sprites fix which drawers stand open.
const looks={
    'desk-drawer':['01F236','02F59','02F63','02F65'],
    'desk-drawer-open':['01F235','02F60','19F74'],
    'desk-drawer-fan':['04F193','04F199'],
    'desk-drawer-papers':['04F194'],
    'desk-drawer-books':['04F195'],
};
export default {
    name:'Desk, drawer end',
    models:Object.fromEntries(Object.entries(looks).flatMap(([model,tags])=>tags.map(tag=>[tag,model]))),
};
