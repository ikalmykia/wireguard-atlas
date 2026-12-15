const test=require("node:test"),assert=require("node:assert/strict");
const F=require("../assets/config.js"),C=require("../assets/cidr.js");
test("only target peer changes; keys, comments and CRLF remain",()=>{
const s="[Interface]\r\nPrivateKey = secret\r\n\r\n[Peer]\r\nPublicKey = one\r\nAllowedIPs = 8.8.8.8/32 # comment\r\nEndpoint = a:1\r\n[Peer]\r\nPublicKey = two\r\nAllowedIPs = 1.1.1.1/32\r\n";
const p=F.parseConfig(s);assert.equal(p.peers.length,2);
assert.equal(F.replace(p,"0",C.parse("9.9.9.9").nets),s.replace("8.8.8.8/32","9.9.9.9/32"));
assert.deepEqual(C.cidrs(F.peerNets(p,"all")),["1.1.1.1/32","8.8.8.8/32"]);
});
test("raw list and multiple AllowedIPs",()=>{assert.equal(F.parseConfig("AllowedIPs = 8.8.8.8, 1.1.1.1").peers[0].nets.length,2);const p=F.parseConfig("[Peer]\nAllowedIPs = 1.1.1.1\nAllowedIPs = 8.8.8.8 # keep\n");assert.equal(F.replace(p,0,C.parse("9.9.9.9").nets),"[Peer]\nAllowedIPs = 9.9.9.9/32\n# keep\n")});
test("missing route insertion and malformed IP rejected",()=>{const p=F.parseConfig("[Peer]\nPublicKey = key");assert.equal(F.replace(p,0,C.parse("1.1.1.1").nets),"[Peer]\nAllowedIPs = 1.1.1.1/32\nPublicKey = key");assert.throws(()=>F.peerNets(F.parseConfig("999.1.1.1"),0))});
test("merge keeps target coverage",()=>{const a=C.parse("1.1.1.1").nets,b=C.parse("8.8.8.8").nets;assert.deepEqual(C.cidrs(F.calculate(a,b,"merge")),["1.1.1.1/32","8.8.8.8/32"]);assert.deepEqual(C.cidrs(F.calculate(a,b,"replace")),["8.8.8.8/32"])});
