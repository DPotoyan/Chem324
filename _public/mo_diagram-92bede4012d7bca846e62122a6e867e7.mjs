// A molecular orbital diagram that fills itself: the diatomic molecules H2 to Ne2 and LiH, HF, LiF, CO, NO, CN.
//
// Pick a molecule and a charge. The atomic levels of the two atoms stand at the sides, the molecular orbitals in the
// middle, joined to the atomic orbitals they are made of (a darker line for a larger share). The valence electrons
// drop in from the bottom, two to an orbital, one in each of a degenerate pair first (Hund). The panel on the right
// draws the orbital that was clicked, on a plane through the two nuclei, and gives the bond order and the number of
// unpaired electrons.
//
// The levels come from extended Hückel theory at the measured bond length (scripts/make_ch07_mo_data.py, which also
// writes the DATA block below; its header says how). The picture is drawn from the same coefficients and the same
// Slater orbitals. Heights keep the ORDER of the levels but are not to scale: small gaps are opened up and large
// ones closed, as in a textbook diagram. An ion is filled into the levels of its neutral molecule.
//
// anywidget shape, export default { render({ model, el }) }, reading only model.get. No dependencies.
// Model keys, optional: fontSize (CSS size), molecule (a key such as "N2"), charge (-2 to 2), molecules (list of keys
// to offer, in order), picture (false hides the orbital panel), layout ("wide" puts the orbital panel beside the
// diagram, "stacked" under it; the default "auto" stacks when the widget is narrower than 720 px, as in a page column),
// status and note (false hides the verdict line or the description).

const TEAL = "#107895", CARDINAL = "#C8102E", ORANGE = "#e07b00", GRAY = "#6c757d";
const SVGNS = "http://www.w3.org/2000/svg";

// DATA-BEGIN (written by scripts/make_ch07_mo_data.py; do not edit by hand)
const DATA = [{"key":"H2","A":"H","B":"H","R":0.741,"note":"","electrons":2,"minCharge":-2,"basis":{"s":[[0,"s"],[1,"s"]]},"atoms":[{"symbol":"H","shells":{"s":{"n":1,"zeta":1.3,"E":-13.6}}},{"symbol":"H","shells":{"s":{"n":1,"zeta":1.3,"E":-13.6}}}],"mos":[{"E":-17.56,"type":"s","label":"σ_{1s}","kind":"b","c":[0.5529,0.5529],"gross":[0.5,0.5],"shareB":0.5},{"E":4.2,"type":"s","label":"σ*_{1s}","kind":"a","c":[1.1715,-1.1715],"gross":[0.5,0.5],"shareB":0.5}],"measured":{"0":[74,4.75],"1":[106,2.79]}},{"key":"He2","A":"He","B":"He","R":1.08,"note":"drawn at the bond length of He2+","electrons":4,"minCharge":-2,"basis":{"s":[[0,"s"],[1,"s"]]},"atoms":[{"symbol":"He","shells":{"s":{"n":1,"zeta":1.6875,"E":-24.6}}},{"symbol":"He","shells":{"s":{"n":1,"zeta":1.6875,"E":-24.6}}}],"mos":[{"E":-28.5,"type":"s","label":"σ_{1s}","kind":"b","c":[0.6279,0.6279],"gross":[0.5,0.5],"shareB":0.5},{"E":-17.84,"type":"s","label":"σ*_{1s}","kind":"a","c":[0.8266,-0.8266],"gross":[0.5,0.5],"shareB":0.5}],"measured":{"0":[null,0],"1":[108,2.47]}},{"key":"Li2","A":"Li","B":"Li","R":2.673,"note":"","electrons":2,"minCharge":0,"basis":{"s":[[0,"s"],[0,"p"],[1,"s"],[1,"p"]],"p":[[0,"p"],[1,"p"]]},"atoms":[{"symbol":"Li","shells":{"s":{"n":2,"zeta":0.65,"E":-5.4},"p":{"n":2,"zeta":0.65,"E":-3.5}}},{"symbol":"Li","shells":{"s":{"n":2,"zeta":0.65,"E":-5.4},"p":{"n":2,"zeta":0.65,"E":-3.5}}}],"mos":[{"E":-6.9,"type":"s","label":"σ_{2s}","kind":"b","c":[0.5684,-0.0221,0.5684,0.0221],"gross":[0.506,-0.006,0.506,-0.006],"shareB":0.5},{"E":-4.26,"type":"p","label":"π_{2p}","kind":"b","c":[0.5953,0.5953],"gross":[0.5,0.5],"shareB":0.5},{"E":-3.99,"type":"s","label":"σ*_{2s}","kind":"a","c":[-0.396,0.5366,0.396,0.5366],"gross":[0.171,0.329,0.171,0.329],"shareB":0.5},{"E":-3.63,"type":"s","label":"σ_{2p}","kind":"b","c":[0.197,-0.6835,0.197,0.6835],"gross":[-0.006,0.506,-0.006,0.506],"shareB":0.5},{"E":-1.67,"type":"p","label":"π*_{2p}","kind":"a","c":[0.9212,-0.9212],"gross":[0.5,0.5],"shareB":0.5},{"E":38.59,"type":"s","label":"σ*_{2p}","kind":"a","c":[2.2744,1.6038,-2.2744,1.6038],"gross":[0.329,0.171,0.329,0.171],"shareB":0.5}],"measured":{"0":[267,1.1]}},{"key":"Be2","A":"Be","B":"Be","R":2.45,"note":"","electrons":4,"minCharge":-2,"basis":{"s":[[0,"s"],[0,"p"],[1,"s"],[1,"p"]],"p":[[0,"p"],[1,"p"]]},"atoms":[{"symbol":"Be","shells":{"s":{"n":2,"zeta":0.975,"E":-10.0},"p":{"n":2,"zeta":0.975,"E":-6.0}}},{"symbol":"Be","shells":{"s":{"n":2,"zeta":0.975,"E":-10.0},"p":{"n":2,"zeta":0.975,"E":-6.0}}}],"mos":[{"E":-12.04,"type":"s","label":"σ_{2s}","kind":"b","c":[0.6049,-0.0049,0.6049,0.0049],"gross":[0.501,-0.001,0.501,-0.001],"shareB":0.5},{"E":-7.47,"type":"s","label":"σ*_{2s}","kind":"a","c":[-0.5781,0.4034,0.5781,0.4034],"gross":[0.301,0.199,0.301,0.199],"shareB":0.5},{"E":-6.8,"type":"p","label":"π_{2p}","kind":"b","c":[0.641,0.641],"gross":[0.5,0.5],"shareB":0.5},{"E":-6.7,"type":"s","label":"σ_{2p}","kind":"b","c":[-0.1769,0.6396,-0.1769,-0.6396],"gross":[-0.001,0.501,-0.001,0.501],"shareB":0.5},{"E":-4.75,"type":"p","label":"π*_{2p}","kind":"a","c":[0.799,-0.799],"gross":[0.5,0.5],"shareB":0.5},{"E":6.4,"type":"s","label":"σ*_{2p}","kind":"a","c":[0.9568,1.0059,-0.9568,1.0059],"gross":[0.199,0.301,0.199,0.301],"shareB":0.5}],"measured":{"0":[245,0.1]}},{"key":"B2","A":"B","B":"B","R":1.59,"note":"","electrons":6,"minCharge":-2,"basis":{"s":[[0,"s"],[0,"p"],[1,"s"],[1,"p"]],"p":[[0,"p"],[1,"p"]]},"atoms":[{"symbol":"B","shells":{"s":{"n":2,"zeta":1.3,"E":-15.2},"p":{"n":2,"zeta":1.3,"E":-8.5}}},{"symbol":"B","shells":{"s":{"n":2,"zeta":1.3,"E":-15.2},"p":{"n":2,"zeta":1.3,"E":-8.5}}}],"mos":[{"E":-18.88,"type":"s","label":"σ_{2s}","kind":"b","c":[0.591,-0.0288,0.591,0.0288],"gross":[0.507,-0.007,0.507,-0.007],"shareB":0.5},{"E":-10.6,"type":"s","label":"σ*_{2s}","kind":"a","c":[-0.5049,0.4687,0.5049,0.4687],"gross":[0.242,0.258,0.242,0.258],"shareB":0.5},{"E":-9.98,"type":"p","label":"π_{2p}","kind":"b","c":[0.6198,0.6198],"gross":[0.5,0.5],"shareB":0.5},{"E":-9.24,"type":"s","label":"σ_{2p}","kind":"b","c":[-0.1751,0.6524,-0.1751,-0.6524],"gross":[-0.007,0.507,-0.007,0.507],"shareB":0.5},{"E":-5.75,"type":"p","label":"π*_{2p}","kind":"a","c":[0.846,-0.846],"gross":[0.5,0.5],"shareB":0.5},{"E":32.1,"type":"s","label":"σ*_{2p}","kind":"a","c":[-1.3882,-1.2056,1.3882,-1.2056],"gross":[0.258,0.242,0.258,0.242],"shareB":0.5}],"measured":{"0":[159,3.0]}},{"key":"C2","A":"C","B":"C","R":1.243,"note":"","electrons":8,"minCharge":-2,"basis":{"s":[[0,"s"],[0,"p"],[1,"s"],[1,"p"]],"p":[[0,"p"],[1,"p"]]},"atoms":[{"symbol":"C","shells":{"s":{"n":2,"zeta":1.625,"E":-21.4},"p":{"n":2,"zeta":1.625,"E":-11.4}}},{"symbol":"C","shells":{"s":{"n":2,"zeta":1.625,"E":-21.4},"p":{"n":2,"zeta":1.625,"E":-11.4}}}],"mos":[{"E":-26.71,"type":"s","label":"σ_{2s}","kind":"b","c":[0.59,-0.0362,0.59,0.0362],"gross":[0.508,-0.008,0.508,-0.008],"shareB":0.5},{"E":-14.54,"type":"s","label":"σ*_{2s}","kind":"a","c":[0.498,-0.4731,-0.498,-0.4731],"gross":[0.236,0.264,0.236,0.264],"shareB":0.5},{"E":-13.45,"type":"p","label":"π_{2p}","kind":"b","c":[0.6165,0.6165],"gross":[0.5,0.5],"shareB":0.5},{"E":-12.28,"type":"s","label":"σ_{2p}","kind":"b","c":[-0.171,0.6552,-0.171,-0.6552],"gross":[-0.008,0.508,-0.008,0.508],"shareB":0.5},{"E":-7.46,"type":"p","label":"π*_{2p}","kind":"a","c":[-0.8548,0.8548],"gross":[0.5,0.5],"shareB":0.5},{"E":52.7,"type":"s","label":"σ*_{2p}","kind":"a","c":[-1.4752,-1.2491,1.4752,-1.2491],"gross":[0.264,0.236,0.264,0.236],"shareB":0.5}],"measured":{"0":[124,6.2]}},{"key":"N2","A":"N","B":"N","R":1.098,"note":"","electrons":10,"minCharge":-2,"basis":{"s":[[0,"s"],[0,"p"],[1,"s"],[1,"p"]],"p":[[0,"p"],[1,"p"]]},"atoms":[{"symbol":"N","shells":{"s":{"n":2,"zeta":1.95,"E":-26.0},"p":{"n":2,"zeta":1.95,"E":-13.4}}},{"symbol":"N","shells":{"s":{"n":2,"zeta":1.95,"E":-26.0},"p":{"n":2,"zeta":1.95,"E":-13.4}}}],"mos":[{"E":-32.09,"type":"s","label":"σ_{2s}","kind":"b","c":[0.5971,-0.034,0.5971,0.034],"gross":[0.507,-0.007,0.507,-0.007],"shareB":0.5},{"E":-17.74,"type":"s","label":"σ*_{2s}","kind":"a","c":[-0.5367,0.442,0.5367,0.442],"gross":[0.263,0.237,0.263,0.237],"shareB":0.5},{"E":-15.6,"type":"p","label":"π_{2p}","kind":"b","c":[0.625,0.625],"gross":[0.5,0.5],"shareB":0.5},{"E":-14.59,"type":"s","label":"σ_{2p}","kind":"b","c":[-0.1658,0.6478,-0.1658,-0.6478],"gross":[-0.007,0.507,-0.007,0.507],"shareB":0.5},{"E":-9.49,"type":"p","label":"π*_{2p}","kind":"a","c":[-0.8334,0.8334],"gross":[0.5,0.5],"shareB":0.5},{"E":41.45,"type":"s","label":"σ*_{2p}","kind":"a","c":[1.2593,1.1524,-1.2593,1.1524],"gross":[0.237,0.263,0.237,0.263],"shareB":0.5}],"measured":{"0":[110,9.8],"1":[112,8.7]}},{"key":"O2","A":"O","B":"O","R":1.208,"note":"","electrons":12,"minCharge":-2,"basis":{"s":[[0,"s"],[0,"p"],[1,"s"],[1,"p"]],"p":[[0,"p"],[1,"p"]]},"atoms":[{"symbol":"O","shells":{"s":{"n":2,"zeta":2.275,"E":-32.3},"p":{"n":2,"zeta":2.275,"E":-14.8}}},{"symbol":"O","shells":{"s":{"n":2,"zeta":2.275,"E":-32.3},"p":{"n":2,"zeta":2.275,"E":-14.8}}}],"mos":[{"E":-37.58,"type":"s","label":"σ_{2s}","kind":"b","c":[0.63,-0.019,0.63,0.019],"gross":[0.503,-0.003,0.503,-0.003],"shareB":0.5},{"E":-24.49,"type":"s","label":"σ*_{2s}","kind":"a","c":[-0.7077,0.2298,0.7077,0.2298],"gross":[0.413,0.087,0.413,0.087],"shareB":0.5},{"E":-16.47,"type":"s","label":"σ_{2p}","kind":"b","c":[0.1368,-0.6366,0.1368,0.6366],"gross":[-0.003,0.503,-0.003,0.503],"shareB":0.5},{"E":-16.22,"type":"p","label":"π_{2p}","kind":"b","c":[0.6605,0.6605],"gross":[0.5,0.5],"shareB":0.5},{"E":-12.9,"type":"p","label":"π*_{2p}","kind":"a","c":[0.7652,-0.7652],"gross":[0.5,0.5],"shareB":0.5},{"E":0.62,"type":"s","label":"σ*_{2p}","kind":"a","c":[0.5983,0.9193,-0.5983,0.9193],"gross":[0.087,0.413,0.087,0.413],"shareB":0.5}],"measured":{"0":[121,5.1],"1":[112,null],"-1":[135,null],"-2":[149,null]}},{"key":"F2","A":"F","B":"F","R":1.412,"note":"","electrons":14,"minCharge":-2,"basis":{"s":[[0,"s"],[0,"p"],[1,"s"],[1,"p"]],"p":[[0,"p"],[1,"p"]]},"atoms":[{"symbol":"F","shells":{"s":{"n":2,"zeta":2.425,"E":-40.0},"p":{"n":2,"zeta":2.425,"E":-17.4}}},{"symbol":"F","shells":{"s":{"n":2,"zeta":2.425,"E":-40.0},"p":{"n":2,"zeta":2.425,"E":-17.4}}}],"mos":[{"E":-43.85,"type":"s","label":"σ_{2s}","kind":"b","c":[0.6609,-0.0048,0.6609,0.0048],"gross":[0.501,-0.001,0.501,-0.001],"shareB":0.5},{"E":-34.96,"type":"s","label":"σ*_{2s}","kind":"a","c":[0.7498,-0.0638,-0.7498,-0.0638],"gross":[0.488,0.012,0.488,0.012],"shareB":0.5},{"E":-19.15,"type":"s","label":"σ_{2p}","kind":"b","c":[-0.0986,0.65,-0.0986,-0.65],"gross":[-0.001,0.501,-0.001,0.501],"shareB":0.5},{"E":-18.2,"type":"p","label":"π_{2p}","kind":"b","c":[0.685,0.685],"gross":[0.5,0.5],"shareB":0.5},{"E":-16.49,"type":"p","label":"π*_{2p}","kind":"a","c":[0.7315,-0.7315],"gross":[0.5,0.5],"shareB":0.5},{"E":-11.83,"type":"s","label":"σ*_{2p}","kind":"a","c":[0.2342,0.8148,-0.2342,0.8148],"gross":[0.012,0.488,0.012,0.488],"shareB":0.5}],"measured":{"0":[141,1.6]}},{"key":"Ne2","A":"Ne","B":"Ne","R":1.75,"note":"drawn at 175 pm","electrons":16,"minCharge":-2,"basis":{"s":[[0,"s"],[0,"p"],[1,"s"],[1,"p"]],"p":[[0,"p"],[1,"p"]]},"atoms":[{"symbol":"Ne","shells":{"s":{"n":2,"zeta":2.879,"E":-43.2},"p":{"n":2,"zeta":2.879,"E":-20.0}}},{"symbol":"Ne","shells":{"s":{"n":2,"zeta":2.879,"E":-43.2},"p":{"n":2,"zeta":2.879,"E":-20.0}}}],"mos":[{"E":-43.96,"type":"s","label":"σ_{2s}","kind":"b","c":[0.6986,0.0029,0.6986,-0.0029],"gross":[0.5,0.0,0.5,0.0],"shareB":0.5},{"E":-42.4,"type":"s","label":"σ*_{2s}","kind":"a","c":[0.7156,-0.0051,-0.7156,-0.0051],"gross":[0.5,0.0,0.5,0.0],"shareB":0.5},{"E":-20.63,"type":"s","label":"σ_{2p}","kind":"b","c":[-0.0258,0.6916,-0.0258,-0.6916],"gross":[0.0,0.5,0.0,0.5],"shareB":0.5},{"E":-20.11,"type":"p","label":"π_{2p}","kind":"b","c":[0.7044,0.7044],"gross":[0.5,0.5],"shareB":0.5},{"E":-19.88,"type":"p","label":"π*_{2p}","kind":"a","c":[-0.7098,0.7098],"gross":[0.5,0.5],"shareB":0.5},{"E":-19.23,"type":"s","label":"σ*_{2p}","kind":"a","c":[0.0301,0.7246,-0.0301,0.7246],"gross":[0.0,0.5,0.0,0.5],"shareB":0.5}],"measured":{"0":[null,0]}},{"key":"LiH","A":"Li","B":"H","R":1.595,"note":"","electrons":2,"minCharge":-2,"basis":{"s":[[0,"s"],[0,"p"],[1,"s"]],"p":[[0,"p"]]},"atoms":[{"symbol":"Li","shells":{"s":{"n":2,"zeta":0.65,"E":-5.4},"p":{"n":2,"zeta":0.65,"E":-3.5}}},{"symbol":"H","shells":{"s":{"n":1,"zeta":1.3,"E":-13.6}}}],"mos":[{"E":-13.75,"type":"s","label":"σ","kind":"b","c":[0.1205,-0.0471,0.971],"gross":[0.057,-0.02,0.963],"shareB":0.963},{"E":-4.58,"type":"s","label":"Li 2s","kind":"n","c":[0.8215,-0.5569,-0.1543],"gross":[0.629,0.351,0.019],"shareB":0.019},{"E":-3.5,"type":"p","label":"Li 2p","kind":"n","c":[1.0],"gross":[1.0],"shareB":0.0},{"E":1.77,"type":"s","label":"σ*","kind":"a","c":[0.7174,1.0248,-0.7747],"gross":[0.314,0.668,0.018],"shareB":0.018}],"measured":{"0":[160,2.5]}},{"key":"HF","A":"H","B":"F","R":0.917,"note":"","electrons":8,"minCharge":-2,"basis":{"s":[[0,"s"],[1,"s"],[1,"p"]],"p":[[1,"p"]]},"atoms":[{"symbol":"H","shells":{"s":{"n":1,"zeta":1.3,"E":-13.6}}},{"symbol":"F","shells":{"s":{"n":2,"zeta":2.425,"E":-40.0},"p":{"n":2,"zeta":2.425,"E":-17.4}}}],"mos":[{"E":-40.37,"type":"s","label":"F 2s","kind":"n","c":[0.1145,0.9427,0.0326],"gross":[0.062,0.939,-0.0],"shareB":0.938},{"E":-17.73,"type":"s","label":"σ","kind":"b","c":[-0.1529,0.0927,0.9344],"gross":[0.071,0.002,0.927],"shareB":0.929},{"E":-17.4,"type":"p","label":"F 2p","kind":"n","c":[1.0],"gross":[1.0],"shareB":1.0},{"E":3.87,"type":"s","label":"σ*","kind":"a","c":[1.2328,-0.6605,0.5904],"gross":[0.867,0.059,0.073],"shareB":0.133}],"measured":{"0":[92,5.9]}},{"key":"LiF","A":"Li","B":"F","R":1.564,"note":"","electrons":8,"minCharge":-2,"basis":{"s":[[0,"s"],[0,"p"],[1,"s"],[1,"p"]],"p":[[0,"p"],[1,"p"]]},"atoms":[{"symbol":"Li","shells":{"s":{"n":2,"zeta":0.65,"E":-5.4},"p":{"n":2,"zeta":0.65,"E":-3.5}}},{"symbol":"F","shells":{"s":{"n":2,"zeta":2.425,"E":-40.0},"p":{"n":2,"zeta":2.425,"E":-17.4}}}],"mos":[{"E":-40.3,"type":"s","label":"F 2s","kind":"n","c":[-0.005,-0.0929,1.0363,-0.0069],"gross":[-0.001,-0.031,1.033,-0.0],"shareB":1.0},{"E":-17.4,"type":"p","label":"F 2p","kind":"n","c":[0.0087,0.9988],"gross":[0.001,0.999],"shareB":0.999},{"E":-17.4,"type":"s","label":"σ","kind":"b","c":[0.0028,-0.0045,0.0005,0.9999],"gross":[-0.0,0.0,-0.0,1.0],"shareB":1.0},{"E":-4.74,"type":"s","label":"Li 2s","kind":"n","c":[0.8427,-0.5368,-0.0568,0.0142],"gross":[0.696,0.301,0.003,-0.0],"shareB":0.003},{"E":-3.2,"type":"p","label":"Li 2p","kind":"n","c":[1.0095,-0.1471],"gross":[0.999,0.001],"shareB":0.001},{"E":4.7,"type":"s","label":"σ*","kind":"a","c":[0.6315,0.97,-0.5059,0.1172],"gross":[0.305,0.73,-0.035,0.0],"shareB":0.0}],"measured":{"0":[156,5.9]}},{"key":"CO","A":"C","B":"O","R":1.128,"note":"","electrons":10,"minCharge":-2,"basis":{"s":[[0,"s"],[0,"p"],[1,"s"],[1,"p"]],"p":[[0,"p"],[1,"p"]]},"atoms":[{"symbol":"C","shells":{"s":{"n":2,"zeta":1.625,"E":-21.4},"p":{"n":2,"zeta":1.625,"E":-11.4}}},{"symbol":"O","shells":{"s":{"n":2,"zeta":2.275,"E":-32.3},"p":{"n":2,"zeta":2.275,"E":-14.8}}}],"mos":[{"E":-34.52,"type":"s","label":"σ_{2s}","kind":"b","c":[0.3394,-0.0303,0.8236,0.038],"gross":[0.229,-0.011,0.784,-0.002],"shareB":0.782},{"E":-17.18,"type":"s","label":"σ*_{2s}","kind":"a","c":[-0.6025,0.2926,0.3554,0.6054],"gross":[0.393,0.085,0.088,0.435],"shareB":0.522},{"E":-15.63,"type":"p","label":"π_{2p}","kind":"b","c":[0.3712,0.8381],"gross":[0.218,0.782],"shareB":0.782},{"E":-14.43,"type":"s","label":"σ_{2p}","kind":"b","c":[0.4239,-0.6006,-0.0235,0.6363],"gross":[0.086,0.481,0.003,0.429],"shareB":0.432},{"E":-9.18,"type":"p","label":"π*_{2p}","kind":"a","c":[0.9658,-0.6068],"gross":[0.782,0.218],"shareB":0.218},{"E":29.86,"type":"s","label":"σ*_{2p}","kind":"a","c":[1.055,1.2066,-1.1591,0.8676],"gross":[0.292,0.445,0.125,0.139],"shareB":0.264}],"measured":{"0":[113,11.1]}},{"key":"NO","A":"N","B":"O","R":1.151,"note":"","electrons":11,"minCharge":-2,"basis":{"s":[[0,"s"],[0,"p"],[1,"s"],[1,"p"]],"p":[[0,"p"],[1,"p"]]},"atoms":[{"symbol":"N","shells":{"s":{"n":2,"zeta":1.95,"E":-26.0},"p":{"n":2,"zeta":1.95,"E":-13.4}}},{"symbol":"O","shells":{"s":{"n":2,"zeta":2.275,"E":-32.3},"p":{"n":2,"zeta":2.275,"E":-14.8}}}],"mos":[{"E":-35.59,"type":"s","label":"σ_{2s}","kind":"b","c":[0.4467,-0.0168,0.7589,0.0359],"gross":[0.316,-0.005,0.693,-0.004],"shareB":0.689},{"E":-20.15,"type":"s","label":"σ*_{2s}","kind":"a","c":[0.7157,-0.3375,-0.496,-0.3772],"gross":[0.477,0.141,0.187,0.194],"shareB":0.381},{"E":-16.02,"type":"p","label":"π_{2p}","kind":"b","c":[0.5162,0.7566],"gross":[0.347,0.653],"shareB":0.653},{"E":-15.66,"type":"s","label":"σ_{2p}","kind":"b","c":[0.2209,-0.5814,0.0953,0.6912],"gross":[0.004,0.446,-0.006,0.556],"shareB":0.55},{"E":-11.24,"type":"p","label":"π*_{2p}","kind":"a","c":[0.8821,-0.6871],"gross":[0.653,0.347],"shareB":0.347},{"E":14.6,"type":"s","label":"σ*_{2p}","kind":"a","c":[0.8723,1.0624,-0.8939,0.9226],"gross":[0.203,0.417,0.126,0.254],"shareB":0.38}],"measured":{"0":[115,6.5],"1":[106,null]}},{"key":"CN","A":"C","B":"N","R":1.172,"note":"","electrons":9,"minCharge":-2,"basis":{"s":[[0,"s"],[0,"p"],[1,"s"],[1,"p"]],"p":[[0,"p"],[1,"p"]]},"atoms":[{"symbol":"C","shells":{"s":{"n":2,"zeta":1.625,"E":-21.4},"p":{"n":2,"zeta":1.625,"E":-11.4}}},{"symbol":"N","shells":{"s":{"n":2,"zeta":1.95,"E":-26.0},"p":{"n":2,"zeta":1.95,"E":-13.4}}}],"mos":[{"E":-29.67,"type":"s","label":"σ_{2s}","kind":"b","c":[0.4725,-0.0303,0.7077,0.0388],"gross":[0.37,-0.009,0.644,-0.005],"shareB":0.639},{"E":-16.02,"type":"s","label":"σ*_{2s}","kind":"a","c":[-0.5444,0.3386,0.4423,0.5821],"gross":[0.31,0.128,0.159,0.403],"shareB":0.562},{"E":-14.67,"type":"p","label":"π_{2p}","kind":"b","c":[0.4713,0.7556],"gross":[0.326,0.674],"shareB":0.674},{"E":-13.46,"type":"s","label":"σ_{2p}","kind":"b","c":[-0.3321,0.6566,-0.0294,-0.6169],"gross":[0.034,0.546,-0.004,0.424],"shareB":0.42},{"E":-8.41,"type":"p","label":"π*_{2p}","kind":"a","c":[0.9328,-0.722],"gross":[0.674,0.326],"shareB":0.326},{"E":42.19,"type":"s","label":"σ*_{2p}","kind":"a","c":[-1.2634,-1.2573,1.3523,-1.052],"gross":[0.286,0.335,0.201,0.178],"shareB":0.379}],"measured":{"0":[117,7.7]}}];
// DATA-END

const BY = Object.fromEntries(DATA.map((m) => [m.key, m]));
const A0 = 0.529177;
const KIND = { b: "bonding", a: "antibonding", n: "nonbonding" };

// ---------------------------------------------------------------- the physics

// electrons in each orbital, lowest first; a pi level is two orbitals and holds four
function fill(mol, charge = 0) {
  let left = Math.max(0, mol.electrons - charge);
  return mol.mos.map((mo) => { const n = Math.min(left, mo.type === "p" ? 4 : 2); left -= n; return n; });
}
const capacity = (mol) => mol.mos.reduce((s, mo) => s + (mo.type === "p" ? 4 : 2), 0);
// Hund: a half-filled or less than half-filled pi pair keeps its electrons unpaired
const unpairedIn = (mo, n) => (mo.type === "p" ? (n <= 2 ? n : 4 - n) : n % 2);
function summary(mol, charge = 0) {
  const occ = fill(mol, charge);
  let nb = 0, na = 0, unpaired = 0;
  mol.mos.forEach((mo, i) => { if (mo.kind === "b") nb += occ[i]; if (mo.kind === "a") na += occ[i]; unpaired += unpairedIn(mo, occ[i]); });
  return { occ, nb, na, order: (nb - na) / 2, unpaired, electrons: occ.reduce((a, b) => a + b, 0) };
}

const FACT = [1, 1, 2, 6, 24, 120, 720];
const radial = (n, zeta, r) => Math.pow(2 * zeta, n + 0.5) / Math.sqrt(FACT[2 * n]) * Math.pow(r, n - 1) * Math.exp(-zeta * r);
// the orbital at a point of the plane through the nuclei: z along the bond from atom A, x across it (bohr)
function psi(mol, mo, x, z) {
  const R = mol.R / A0, basis = mol.basis[mo.type];
  let v = 0;
  for (let k = 0; k < basis.length; k++) {
    const [at, sh] = basis[k], s = mol.atoms[at].shells[sh];
    const dz = z - (at ? R : 0), r = Math.max(1e-6, Math.hypot(x, dz));
    const f = radial(s.n, s.zeta, r);
    v += mo.c[k] * f * (sh === "s" ? 0.28209479 : 0.48860251 * (mo.type === "p" ? x : dz) / r);
  }
  return v;
}

// ---------------------------------------------------------------- drawing

const W = 1000, H = 440, XA = 130, XM = 325, XB = 520, Y0 = 62, Y1 = 414, PW = 325, PH = 190;

const CSS = `
.mo-root { --mo-fg: #212529; --mo-muted: #6c757d; --mo-border: #ced4da; --mo-btn: #f8f9fa; --mo-card: #ffffff;
  --mo-teal: ${TEAL}; --mo-orange: ${ORANGE}; --mo-gray: #868e96; --mo-red: ${CARDINAL}; --mo-on: #e7f1f4; --mo-ao: #adb5bd;
  color: var(--mo-fg); background: var(--mo-card); border: 1px solid var(--mo-border); border-radius: 10px;
  padding: 0.7em 1em; text-align: left; line-height: 1.4; letter-spacing: normal; font-family: inherit;
  box-sizing: border-box; max-width: 100%; margin: 0.6em 0 1.2em; }
.mo-root.mo-dark { --mo-fg: #e9ecef; --mo-muted: #adb5bd; --mo-border: #495057; --mo-btn: #2b3035; --mo-card: #1e2125;
  --mo-teal: #45a9c6; --mo-orange: #f59f3a; --mo-gray: #adb5bd; --mo-red: #f05d6f; --mo-on: #1f3a44; --mo-ao: #6c757d; }
.mo-controls { display: flex; flex-wrap: wrap; align-items: center; gap: 0.35em 1.2em; margin: 0 0 0.3em; }
.mo-group { display: flex; flex-wrap: wrap; align-items: center; gap: 0.3em; }
.mo-lab { color: var(--mo-muted); margin-right: 0.1em; }
.mo-btn { font: inherit; color: var(--mo-fg); background: var(--mo-btn); border: 1px solid var(--mo-border);
  border-radius: 999px; padding: 0.1em 0.62em; cursor: pointer; line-height: 1.5; margin: 0; }
.mo-btn:hover { border-color: ${TEAL}; }
.mo-btn:disabled { opacity: 0.45; cursor: default; }
.mo-btn.mo-active { border-color: var(--mo-teal); background: var(--mo-on); font-weight: 600; }
.mo-btn.mo-go { border-color: var(--mo-teal); font-weight: 600; }
.mo-btn sub, .mo-btn sup, .mo-status sub, .mo-status sup, .mo-charge sub, .mo-charge sup { font-size: 70%; line-height: 0; }
.mo-charge { display: inline-block; min-width: 3.2em; text-align: center; font-weight: 600; }
.mo-plot { display: block; width: 100%; height: auto; }
.mo-plot text { font-family: inherit; fill: var(--mo-fg); }
.mo-plot .mo-halo { paint-order: stroke; stroke: var(--mo-card); stroke-width: 5px; stroke-linejoin: round; }
.mo-row { cursor: pointer; }
.mo-status { font-weight: 600; margin: 0.2em 0 0; min-height: 2.8em; }
.mo-note { color: var(--mo-muted); }
`;

function svg(tag, attrs, parent) {
  const e = document.createElementNS(SVGNS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(e);
  return e;
}
function html(tag, cls, parent, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  if (parent) parent.appendChild(e);
  return e;
}
// text with _{subscripts} and ^{superscripts}: SVG has neither
function rich(t, str) {
  t.textContent = "";
  let shift = 0;
  String(str).split(/([_^]\{[^}]*\})/).forEach((part) => {
    if (!part) return;
    const ts = document.createElementNS(SVGNS, "tspan"), small = /^[_^]\{/.test(part);
    ts.textContent = small ? part.slice(2, -1) : part;
    const want = small ? (part[0] === "_" ? 0.3 : -0.45) : 0;
    if (small) ts.setAttribute("font-size", "72%");
    if (want !== shift) ts.setAttribute("dy", ((want - shift) * (small ? 1 : 0.72)).toFixed(3) + "em");
    shift = want;
    t.appendChild(ts);
  });
}
const num = (v, n = 1) => v.toFixed(n).replace("-", "−");
const sup = (q) => (q === 0 ? "" : (Math.abs(q) > 1 ? Math.abs(q) : "") + (q > 0 ? "+" : "−"));
const formula = (mol) => mol.key.replace(/(\d)/g, "_{$1}");
const nameHTML = (mol, q) => mol.key.replace(/(\d)/g, "<sub>$1</sub>") + (q ? `<sup>${sup(q)}</sup>` : "");
const nameSVG = (mol, q) => formula(mol) + (q ? `^{${sup(q)}}` : "");
const shellName = (atom, sh) => atom.shells[sh].n + sh;

// heights that keep the order of the levels: every gap is drawn between 27 and 46 units, whatever its size in eV
function heights(mol) {
  const all = [];
  mol.atoms.forEach((a) => Object.values(a.shells).forEach((s) => all.push(s.E)));
  mol.mos.forEach((mo) => all.push(mo.E));
  all.sort((a, b) => a - b);
  const levels = [all[0]];
  all.forEach((e) => { if (e - levels[levels.length - 1] > 0.03) levels.push(e); });
  const pos = [0];
  for (let i = 1; i < levels.length; i++) pos.push(pos[i - 1] + Math.max(27, Math.min(46, 7 * (levels[i] - levels[i - 1]))));
  const total = pos[pos.length - 1] || 1, scale = Math.min(1.3, (Y1 - Y0) / total);
  const mid = (Y0 + Y1) / 2, off = mid + total * scale / 2;
  return (E) => {
    let k = 0;
    for (let i = 0; i < levels.length; i++) if (Math.abs(levels[i] - E) < Math.abs(levels[k] - E)) k = i;
    return off - pos[k] * scale;
  };
}

function render({ model, el }) {
  const get = (k, d) => { try { const v = model.get(k); return v === undefined || v === null ? d : v; } catch (e) { return d; } };

  const style = html("style", null, el); style.textContent = CSS;
  const root = html("div", "mo-root", el);
  root.setAttribute("data-prevent-swipe", "");
  root.style.fontSize = get("fontSize", "15px");

  const offered = (Array.isArray(get("molecules", null)) ? get("molecules", null) : DATA.map((m) => m.key)).filter((k) => BY[k]);
  let key = BY[get("molecule", "N2")] && offered.includes(get("molecule", "N2")) ? get("molecule", "N2") : offered[0];
  let charge = Math.max(-2, Math.min(2, Math.round(+get("charge", 0)) || 0));
  charge = Math.max(charge, BY[key].minCharge ?? -2);
  let selected = -1, shown = 0, timer = null;
  const showPicture = get("picture", true) !== false;
  // the orbital panel stands beside the diagram, or under it when the widget is narrow (a page column)
  const forced = get("layout", "auto");
  let stacked = forced === "stacked";
  const geo = () => (stacked ? { W: 650, H: 698, PX: 24, PY: 474, titleY: 460, TX: 372, TY: 502, orderY: 610 }
    : { W, H, PX: 660, PY: 62, titleY: 34, TX: 660, TY: 62 + PH + 51, orderY: H - 52 });

  const controls = html("div", "mo-controls", root);
  const group = (label) => { const g = html("div", "mo-group", controls); if (label) html("span", "mo-lab", g, label); return g; };
  const button = (parent, label, fn, cls = "mo-btn") => {
    const b = html("button", cls, parent); b.type = "button"; b.innerHTML = label;
    b.addEventListener("click", () => { b.blur(); fn(); });
    return b;
  };
  const molBtn = {};
  const same = offered.filter((k) => BY[k].A === BY[k].B), mixed = offered.filter((k) => BY[k].A !== BY[k].B);
  [[same, mixed.length ? "same atoms:" : ""], [mixed, same.length ? "different atoms:" : ""]].forEach(([list, label]) => {
    if (!list.length) return;
    const g = group(label);
    list.forEach((k) => { molBtn[k] = button(g, nameHTML(BY[k], 0), () => { key = k; charge = 0; reset(); }); });
  });
  const gQ = group("charge:");
  const minus = button(gQ, "−", () => { charge -= 1; reset(); });
  const chargeLab = html("span", "mo-charge", gQ);
  const plus = button(gQ, "+", () => { charge += 1; reset(); });
  button(group(""), "fill again", () => refill(), "mo-btn mo-go");

  const plot = svg("svg", { viewBox: `0 0 ${showPicture ? geo().W : 650} ${showPicture ? geo().H : H}`, class: "mo-plot", role: "img",
    "aria-label": "molecular orbital diagram: atomic levels at the sides, molecular orbitals with their electrons in the middle" }, root);
  if (!showPicture) plot.style.maxWidth = "42em";
  const layer = svg("g", {}, plot);
  const status = html("div", "mo-status", root);
  if (get("status", true) === false) status.style.display = "none";
  const note = html("div", "mo-note", root);
  if (get("note", true) === false) note.style.display = "none";
  note.textContent = "Valence orbitals from extended Hückel theory at the measured bond length. Heights keep the order of the " +
    "levels but are not to scale. Click an orbital to see it.";

  const text = (x, y, s, o = {}) => { const t = svg("text", Object.assign({ x, y, "font-size": 16 }, o), layer); rich(t, s); return t; };
  const kindColor = (k) => (k === "b" ? "var(--mo-teal)" : k === "a" ? "var(--mo-orange)" : "var(--mo-gray)");

  // the bars of one molecular orbital: a sigma orbital has one, a pi level two
  const bars = (mo) => (mo.type === "p" ? [[XM - 56, 44], [XM + 56, 44]] : [[XM, 58]]);
  // where electron number k of an orbital goes: [bar, spin up?]; Hund's order for a pi pair
  const seat = (mo, k) => (mo.type === "p" ? [[0, true], [1, true], [0, false], [1, false]][k] : [[0, true], [0, false]][k]);

  function arrow(cx, y, up, color) {
    const y1 = y + (up ? 12 : -12), y2 = y + (up ? -12 : 12), h = up ? 7 : -7;
    svg("line", { x1: cx, x2: cx, y1, y2: y2 + h * 0.6, stroke: color, "stroke-width": 2.1 }, layer);
    svg("polygon", { points: `${cx},${y2} ${cx - 4.2},${y2 + h} ${cx + 4.2},${y2 + h}`, fill: color }, layer);
  }

  function picture(mol, mo, PX) {
    const R = mol.R / A0;
    const pads = mol.atoms.map((a) => Math.max(3.0, Math.min(7, 5.5 / Math.min(...Object.values(a.shells).map((s) => s.zeta)))));
    const pad = pads[0], width = R + pads[0] + pads[1], height = width * PH / PW;
    const nx = 130, ny = Math.round(nx * PH / PW), vals = new Float64Array(nx * ny);
    let vmax = 0;
    // a bonding sigma orbital is drawn positive between the nuclei
    const sign = mo.kind === "b" && mo.type === "s" && psi(mol, mo, 0.01, R / 2) < 0 ? -1 : 1;
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
      const v = sign * psi(mol, mo, height * (0.5 - (j + 0.5) / ny), -pad + width * (i + 0.5) / nx);
      vals[j * nx + i] = v; vmax = Math.max(vmax, Math.abs(v));
    }
    const toX = (z) => PX + PW * (z + pad) / width;
    if (typeof document === "undefined" || !vmax) return { toX };
    const cv = document.createElement("canvas"); cv.width = nx; cv.height = ny;
    const ctx = cv.getContext("2d");
    if (!ctx) return { toX };
    const img = ctx.createImageData(nx, ny), dark = root.classList.contains("mo-dark");
    const pos = dark ? [69, 169, 198] : [16, 120, 149], neg = dark ? [245, 159, 58] : [224, 123, 0];
    for (let k = 0; k < nx * ny; k++) {
      const a = Math.min(1, Math.abs(vals[k]) / (0.55 * vmax)), band = Math.ceil(a * 6 - 0.35) / 6, c = vals[k] > 0 ? pos : neg;
      img.data[4 * k] = c[0]; img.data[4 * k + 1] = c[1]; img.data[4 * k + 2] = c[2];
      img.data[4 * k + 3] = Math.round(235 * Math.max(0, band));
    }
    ctx.putImageData(img, 0, 0);
    return { toX, url: cv.toDataURL() };
  }

  function draw() {
    const mol = BY[key], S = summary(mol, charge), yOf = heights(mol);
    while (layer.firstChild) layer.removeChild(layer.firstChild);
    Object.keys(molBtn).forEach((k) => molBtn[k].classList.toggle("mo-active", k === key));
    chargeLab.innerHTML = nameHTML(mol, charge);
    minus.disabled = charge <= Math.max(-2, mol.minCharge ?? -2) || mol.electrons - charge >= capacity(mol);
    plus.disabled = charge >= 2 || mol.electrons - charge <= 0;

    // headings
    text(XA, 34, mol.atoms[0].symbol, { "text-anchor": "middle", "font-size": 22, "font-weight": 700 });
    text(XB, 34, mol.atoms[1].symbol, { "text-anchor": "middle", "font-size": 22, "font-weight": 700 });
    text(XM, 34, nameSVG(mol, charge), { "text-anchor": "middle", "font-size": 22, "font-weight": 700 });

    // atomic levels
    const aoEdge = [{}, {}];
    mol.atoms.forEach((atom, at) => {
      const xc = at ? XB : XA, dir = at ? 1 : -1;
      Object.keys(atom.shells).forEach((sh) => {
        const y = yOf(atom.shells[sh].E), list = sh === "p" ? [-33, 0, 33] : [0], w = sh === "p" ? 26 : 46;
        list.forEach((dx) => svg("line", { x1: xc + dx - w / 2, x2: xc + dx + w / 2, y1: y, y2: y, stroke: "var(--mo-ao)", "stroke-width": 5, "stroke-linecap": "round" }, layer));
        const half = sh === "p" ? 46 : 23;
        aoEdge[at][sh] = [xc - dir * (half + 5), y];
        text(xc + dir * (half + 12), y - 1, shellName(atom, sh), { "text-anchor": at ? "start" : "end", "font-size": 17 });
        text(xc + dir * (half + 12), y + 16, num(atom.shells[sh].E) + " eV", { "text-anchor": at ? "start" : "end", "font-size": 13.5, style: "fill: var(--mo-muted)" });
      });
    });

    // lines from each molecular orbital to the atomic orbitals it is made of
    mol.mos.forEach((mo) => {
      const y = yOf(mo.E), b = bars(mo), basis = mol.basis[mo.type];
      const edge = [b[0][0] - b[0][1] / 2 - 5, mo.type === "p" ? b[1][0] + b[1][1] / 2 + 5 : XM + 88];
      basis.forEach(([at, sh], k) => {
        const g = Math.max(0, Math.min(1, mo.gross[k]));
        if (g < 0.07) return;
        const [x0, y0] = aoEdge[at][sh];
        svg("line", { x1: x0, y1: y0, x2: edge[at], y2: y, stroke: "var(--mo-muted)", "stroke-width": 1.5, "stroke-dasharray": "5 4",
          "stroke-opacity": (0.22 + 0.78 * g).toFixed(2) }, layer);
      });
    });

    // molecular orbitals and their electrons, in the order they are filled
    let k = 0;
    const ys = mol.mos.map((mo) => yOf(mo.E));
    mol.mos.forEach((mo, i) => {
      const y = ys[i], b = bars(mo), color = kindColor(mo.kind);
      if (i === selected) svg("rect", { x: b[0][0] - b[0][1] / 2 - 9, y: y - 16, width: b[b.length - 1][0] + b[b.length - 1][1] / 2 - b[0][0] + b[0][1] / 2 + 18, height: 32, rx: 8, fill: "var(--mo-on)", stroke: "var(--mo-teal)", "stroke-width": 1 }, layer);
      b.forEach(([cx, w]) => svg("line", { x1: cx - w / 2, x2: cx + w / 2, y1: y, y2: y, stroke: color, "stroke-width": 5.5, "stroke-linecap": "round" }, layer));
      const inBar = [0, 0];
      for (let e = 0; e < S.occ[i]; e++, k++) if (k < shown) inBar[seat(mo, e)[0]] += 1;
      k -= S.occ[i];
      for (let e = 0; e < S.occ[i]; e++, k++) {
        if (k >= shown) continue;
        const [bar, up] = seat(mo, e);
        arrow(b[bar][0] + (inBar[bar] === 2 ? (up ? -7 : 7) : 0), y, up, "var(--mo-fg)");
      }
      // labels stay inside the column of orbitals, clear of the dashed lines: beside a sigma bar, between the two
      // bars of a pi level. A sigma and a pi level drawn at one height have no room, and label outward instead
      const twin = mol.mos.some((o, j) => j !== i && o.type !== mo.type && Math.abs(ys[j] - y) < 14);
      const [lx, anchor] = twin ? (mo.type === "s" ? [XM - 92, "end"] : [XM + 92, "start"]) : mo.type === "s" ? [XM + 37, "start"] : [XM, "middle"];
      text(lx, y + (twin ? -8 : 6), mo.label, { "text-anchor": anchor, "font-size": 17, class: "mo-halo", style: `fill: ${color}` });
      const hit = svg("rect", { x: XM - 100, y: y - 13, width: 245, height: 26, fill: "transparent", class: "mo-row" }, layer);
      hit.addEventListener("click", () => { selected = i; draw(); });
    });

    const orderText = Number.isInteger(S.order) ? String(S.order) : (Math.abs(S.order) >= 1 ? Math.floor(Math.abs(S.order)) + "½" : "½");
    // the orbital that was clicked
    if (showPicture) {
      const G = geo(), PX = G.PX, PY = G.PY;
      const mo = mol.mos[selected], pic = picture(mol, mo, PX), color = kindColor(mo.kind);
      svg("rect", { x: PX, y: PY, width: PW, height: PH, rx: 8, fill: "none", stroke: "var(--mo-border)" }, layer);
      if (pic.url) svg("image", { x: PX, y: PY, width: PW, height: PH, href: pic.url, preserveAspectRatio: "none", style: "clip-path: inset(0 round 8px)" }, layer);
      const R = mol.R / A0, yc = PY + PH / 2;
      [0, R].forEach((z, at) => {
        svg("circle", { cx: pic.toX(z), cy: yc, r: 3.6, fill: "var(--mo-fg)" }, layer);
        text(pic.toX(z), PY + PH + 21, mol.atoms[at].symbol, { "text-anchor": "middle", "font-size": 16, "font-weight": 600 });
      });
      const title = text(PX, G.titleY, mo.label + "   ", { "font-size": 20, "font-weight": 700, style: `fill: ${color}` });
      const tail = document.createElementNS(SVGNS, "tspan");
      tail.textContent = KIND[mo.kind]; tail.setAttribute("font-size", "16"); tail.setAttribute("font-weight", "400");
      title.appendChild(tail);
      // where the orbital sits, in words: the model overstates how far a polar bond leans, so no percentages
      const sB = mo.shareB, big = sB >= 0.5 ? mol.B : mol.A, small = sB >= 0.5 ? mol.A : mol.B, top = Math.max(sB, 1 - sB);
      const cap = mo.type === "p" ? 4 : 2;
      const facts = [`energy ${num(mo.E)} eV`, `holds ${S.occ[selected]} of ${cap} electrons`];
      const lines = (stacked ? facts : [facts.join(", ")]).concat([
        mol.A === mol.B ? "shared equally by the two atoms"
          : top >= 0.985 ? `on ${big} alone`
            : top >= 0.7 ? `mostly on ${big}`
              : top >= 0.55 ? `more on ${big} than on ${small}` : "shared about equally",
      ]);
      lines.forEach((s, j) => text(G.TX, G.TY + 24 * j, s, { "font-size": 16.5, style: "fill: var(--mo-muted)" }));
      text(G.TX, G.orderY, `bond order ${orderText}`, { "font-size": 23, "font-weight": 700 });
      text(G.TX, G.orderY + 28, S.unpaired === 0 ? "all electrons paired" : `${S.unpaired} unpaired electron${S.unpaired > 1 ? "s" : ""}: a magnet`,
        { "font-size": 17, style: S.unpaired ? "fill: var(--mo-red)" : "fill: var(--mo-muted)" });
    }

    // verdict
    let txt = `${nameHTML(mol, charge)}: ${S.electrons} valence electron${S.electrons === 1 ? "" : "s"}, ${S.nb} bonding and ${S.na} antibonding. ` +
      `Bond order (${S.nb} − ${S.na})/2 = ${orderText}. `;
    txt += S.unpaired === 0 ? "All electrons are paired. " : `${S.unpaired} unpaired electron${S.unpaired > 1 ? "s" : ""}: pulled into a magnet. `;
    const m = mol.measured[String(charge)];
    if (m) {
      if (m[1] === 0) txt += "Measured: no bond. ";
      else txt += "Measured: " + [m[0] ? `bond length ${m[0]} pm` : "", m[1] ? `bond energy ${num(m[1])} eV` : ""].filter(Boolean).join(", ") + ". ";
    }
    if (charge !== 0) txt += `Drawn with the levels of ${nameHTML(mol, 0)}.`;
    else if (mol.note) txt += `Levels ${mol.note.replace(/(\d)\+/, "$1<sup>+</sup>").replace(/e2/, "e<sub>2</sub>")}.`;
    status.innerHTML = txt;
  }

  function stop() { if (timer) { clearTimeout(timer); timer = null; } }
  function refill() {
    stop();
    const total = summary(BY[key], charge).electrons;
    shown = 0;
    const tick = () => { timer = null; shown += 1; draw(); if (shown < total) timer = setTimeout(tick, 95); };
    draw();
    if (total) timer = setTimeout(tick, 220);
  }
  function reset() {
    const mol = BY[key], occ = fill(mol, charge);
    selected = 0;
    occ.forEach((n, i) => { if (n > 0) selected = i; });               // the highest orbital that holds an electron
    refill();
  }

  const html0 = typeof document !== "undefined" ? document.documentElement : null;
  const syncDark = () => {
    const dark = !!html0 && html0.classList.contains("dark");
    if (dark !== root.classList.contains("mo-dark")) { root.classList.toggle("mo-dark", dark); draw(); }
  };
  const obs = html0 && typeof MutationObserver !== "undefined" ? new MutationObserver(syncDark) : null;
  if (obs) obs.observe(html0, { attributes: true, attributeFilter: ["class"] });

  const ro = forced === "auto" && showPicture && typeof ResizeObserver !== "undefined" ? new ResizeObserver(() => {
    const w = root.clientWidth;
    if (!w || (w < 720) === stacked) return;
    stacked = w < 720;
    plot.setAttribute("viewBox", `0 0 ${geo().W} ${geo().H}`);
    draw();
  }) : null;
  if (ro) ro.observe(root);

  reset();
  syncDark();
  if (get("animate", true) === false) { stop(); shown = 999; draw(); }

  return () => { stop(); if (obs) obs.disconnect(); if (ro) ro.disconnect(); };
}

export default { render };
export { DATA, fill, summary, psi };
