// Belt goods and small appliances, from the scripts named in models/source/.
// Many also stand on the Appliances Factory conveyors, whose belt is 2 units
// below the floor surface. Their feet or plinths reach down that far, out of
// sight on a floor.
export default {
    runs:{21:'219:21F164-198 256:21F201-219',30:'134:30F158-160'},
    kinds:[
        {name:'Factory copier',placed:18,model:'factory-copier',copies:[{cells:{'21F164':[0,0,0]},at:[13.8,13],yaw:315}]},
        {name:'Slot toaster',placed:26,model:'slot-toaster',copies:[
            {cells:{'21F165':[0,0,0]},at:[9,13],yaw:300},
            {cells:{'21F166':[0,0,0]},at:[11.6,13],yaw:62},
            {cells:{'21F167':[0,0,0]},at:[14.2,10.5]},
            {cells:{'21F168':[0,0,0]},at:[9,11],yaw:270},
        ]},
        {name:'Sheet printer',placed:25,model:'sheet-printer',copies:[
            {cells:{'21F169':[0,0,0]},at:[12.5,11.5]},
            {cells:{'21F170':[0,0,0]},at:[12.9,13.4],yaw:56},
        ]},
        {name:'Step-rim pot',placed:111,model:'step-rim-pot',copies:[
            {cells:{'21F171':[0,0,0]},at:[13.4,13.4]},
            {cells:{'21F172':[0,0,0]},at:[11,11],model:'step-rim-pot-white'},
            {cells:{'21F173':[0,0,0]},at:[17,17],model:'step-rim-pot-white-small'},
            {cells:{'21F174':[0,0,0]},at:[18,18],model:'step-rim-pot-small'},
        ]},
        {name:'Cylinder mixer',placed:11,model:'cylinder-mixer',copies:[
            {cells:{'21F175':[0,0,0]},at:[12.5,14.1],model:'cylinder-mixer-twin'},
            {cells:{'21F179':[0,0,0]},at:[14,14],yaw:350},
            {cells:{'21F180':[0,0,0]},at:[14.2,13.5],yaw:37},
        ]},
        {name:'Arch lounger',placed:23,model:'arch-lounger',copies:[
            {cells:{'21F176':[0,0,0]},at:[15.1,13]},
            {cells:{'21F177':[0,0,0]},at:[12,13.5],yaw:294},
            {cells:{'21F178':[0,0,0]},at:[13.5,14.1],yaw:180},
        ]},
        {name:'Gem canister',placed:24,model:'gem-canister',copies:[
            {cells:{'21F181':[0,0,0]},at:[12.5,11.5]},
            {cells:{'21F182':[0,0,0]},at:[12.5,13.5],model:'gem-canister-medium'},
            {cells:{'21F183':[0,0,0]},at:[16.5,15.5],model:'gem-canister-low'},
        ]},
        {name:'Lever till',placed:23,model:'lever-till-brown',copies:[
            {cells:{'21F184':[0,0,0]},at:[12.5,15],yaw:305,model:'lever-till-gold'},
            {cells:{'21F185':[0,0,0]},at:[13.5,12.5],yaw:270},
            {cells:{'21F186':[0,0,0]},at:[14.5,13.5]},
            {cells:{'21F187':[0,0,0]},at:[14.3,13],yaw:210,model:'lever-till-red'},
            {cells:{'21F188':[0,0,0]},at:[15,13],yaw:210},
            {cells:{'21F189':[0,0,0]},at:[15,13],model:'lever-till-gold'},
            {cells:{'21F190':[0,0,0]},at:[11.5,14.5],yaw:270,model:'lever-till-gray'},
        ]},
        {name:'Coffee maker',placed:161,model:'coffee-maker',copies:[
            {cells:{'21F191':[0,0,0]},at:[13,13],yaw:55},
            {cells:{'21F192':[0,0,0]},at:[13.8,13],yaw:145},
            {cells:{'21F193':[0,0,0]},at:[14.5,13.5],yaw:270},
            {cells:{'21F194':[0,0,0]},at:[13.5,12.1],yaw:165},
            {cells:{'21F195':[0,0,0]},at:[14.5,11.5],yaw:270,model:'coffee-maker-slanted'},
            {cells:{'21F196':[0,0,0]},at:[12.5,11.5],model:'coffee-maker-slanted'},
            {cells:{'21F197':[0,0,0]},at:[14.3,13.5],yaw:322,model:'coffee-maker-slanted'},
            {cells:{'21F198':[0,0,0]},at:[12.8,13],yaw:250,model:'coffee-maker-slanted'},
            {cells:{'30F158':[0,0,0]},at:[14.3,13.5],yaw:322,model:'coffee-maker-slanted'},
            {cells:{'30F159':[0,0,0]},at:[11,13],yaw:250,model:'coffee-maker-slanted'},
            {cells:{'30F160':[0,0,0]},at:[13,13],yaw:55},
        ]},
        {name:'Desk fan',placed:30,model:'desk-fan',copies:[
            {cells:{'21F201':[0,0,0]},at:[15,17],yaw:270},
            {cells:{'21F202':[0,0,0]},at:[15.5,14.5]},
            {cells:{'21F203':[0,0,0]},at:[12.5,11.5],yaw:225},
            {cells:{'21F204':[0,0,0]},at:[13.5,12.5],yaw:85},
        ]},
        {name:'Crook stand',placed:4,model:'crook-stand',copies:[
            {cells:{'21F205':[0,0,0]},at:[17.6,14.5],yaw:270},
            {cells:{'21F206':[0,0,0]},at:[15.9,14.5],yaw:90,model:'crook-stand-short'},
        ]},
        {name:'Hood dryer chair',placed:17,model:'hood-dryer-chair',copies:[
            {cells:{'21F207':[0,0,0]},at:[14.5,13.5]},
            {cells:{'21F208':[0,0,0]},at:[17,15],yaw:270},
            {cells:{'21F209':[0,0,0]},at:[15.5,12.5],yaw:318,model:'hood-dryer-chair-teal'},
            {cells:{'21F210':[0,0,0]},at:[14.5,11.5],yaw:225},
        ]},
        {name:'Floor polisher',placed:16,model:'floor-polisher',copies:[
            {cells:{'21F211':[0,0,0]},at:[13.5,14.5]},
            {cells:{'21F212':[0,0,0]},at:[16.5,13.5],yaw:270},
            {cells:{'21F213':[0,0,0]},at:[14,14],yaw:320},
            {cells:{'21F214':[0,0,0]},at:[14.5,11.5],yaw:258},
        ]},
        {name:'Copper pans',placed:1,model:'copper-pans',copies:[{cells:{'21F215':[0,0,0]},at:[17,11],yaw:315}]},
        {name:'Arch phone',placed:38,model:'arch-phone-brown',copies:[
            {cells:{'21F216':[0,0,0]},at:[15.5,16.5],yaw:270},
            {cells:{'21F217':[0,0,0]},at:[13.5,14.5],model:'arch-phone-cream'},
            {cells:{'21F218':[0,0,0]},at:[16,14.8],yaw:30,model:'arch-phone-gray'},
            {cells:{'21F219':[0,0,0]},at:[13.5,13.5],model:'arch-phone-tan'},
        ]},
    ],
};
