// From models/source/bookcases.py. The sprites fix which books stand where, so each
// piece and each set of books is a model of its own.
const pieces={
    'bookcase-bright':['01F196','07F145'],
    'bookcase-bright-left':['01F204','01F210'],
    'bookcase-bright-right':['01F203','01F209'],
    'bookcase-navy-right':['07F147'],
    'bookcase-dark':['01F201','07F144'],
    'bookcase-burgundy':['07F143'],
    'bookcase-burgundy-right':['01F206','07F150'],
    'bookcase-green-left':['01F205','07F149'],
    'bookcase-empty-left':['07F151'],
    'bookcase-empty-right':['07F152'],
    'bookcase-corner-inside':['01F195'],
    'bookcase-corner-outside':['01F197'],
    'bookcase-corner-west':['01F198'],
    'bookcase-corner-east':['01F199'],
};
export default {
    name:'Bookcase',
    models:Object.fromEntries(Object.entries(pieces).flatMap(([model,tags])=>tags.map(tag=>[tag,model]))),
};
