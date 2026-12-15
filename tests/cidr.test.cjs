const test=require("node:test"),assert=require("node:assert/strict");
const {parse,net,cidrs,difference}=require("../assets/cidr.js");
const n=s=>parse(s).nets;
test("normalize and validate",()=>{
assert.deepEqual(cidrs(n("192.0.2.3/24 192.0.2.1")),["192.0.2.0/24"]);
assert.equal(net("256.0.0.1"),null);assert.equal(net("1.2.3.4/33"),null);assert.equal(net("2001:::1"),null)});
test("merge and compare coverage",()=>{
assert.deepEqual(cidrs(n("192.0.2.0/25 192.0.2.128/25")),["192.0.2.0/24"]);
assert.deepEqual(cidrs(difference(n("192.0.2.0/24"),n("192.0.2.0/25"))),["192.0.2.128/25"]);
assert.deepEqual(cidrs(difference(n("192.0.2.0/24"),n("192.0.2.0/25 192.0.2.128/25"))),[])});
test("IPv6 and full address space",()=>{
assert.deepEqual(cidrs(n("2001:db8::/32 2001:db8::1")),["2001:db8:0:0:0:0:0:0/32"]);
assert.deepEqual(cidrs(difference(n("::/0"),n("::/1"))),["8000:0:0:0:0:0:0:0/1"]);
assert.deepEqual(cidrs(n("0.0.0.0/1 128.0.0.0/1")),["0.0.0.0/0"])});
