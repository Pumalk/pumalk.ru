const test = require('node:test');
const assert = require('node:assert/strict');
const {portfolioLimits,isRussianPhone} = require('../assets/site.js');
test('portfolio limits by breakpoint',()=>{
  assert.deepEqual(portfolioLimits(767),{initial:2,step:2});
  assert.deepEqual(portfolioLimits(768),{initial:2,step:3});
  assert.deepEqual(portfolioLimits(1023),{initial:2,step:3});
  assert.deepEqual(portfolioLimits(1024),{initial:3,step:3});
});
test('Russian phone formats',()=>{
  for (const phone of ['+7 900 000-00-00','8 (900) 000-00-00','+79000000000','89000000000']) assert.equal(isRussianPhone(phone),true);
  for (const phone of ['79000000000','+79000','+790A0000000','+1 900 000 0000','']) assert.equal(isRussianPhone(phone),false);
});
