// Run with Node and @oai/artifact-tool available. Only change in-memory copies.
import {FileBlob, SpreadsheetFile} from "@oai/artifact-tool";
import assert from "node:assert/strict";

for (const file of process.argv.slice(2).length ? process.argv.slice(2) : ["downloads/event-planner.xlsx"]) {
  const book = await SpreadsheetFile.importXlsx(await FileBlob.load(file));
  const sheet = name => book.worksheets.getItem(name);
  const today = sheet("Today"), run = sheet("Run sheet");
  const put = (page, ref, value) => page.getRange(ref).values = [[value]];
  const get = (page, ref) => page.getRange(ref).values[0][0];
  put(run,"C7",15);
  put(run,"A2",18/24);
  put(today,"F2",19.5/24);
  put(today,"G2",10);
  const failures = [];
  function check(expected, test) {
    book.recalculate();
    const result = get(today,"H2");
    if (result !== expected) failures.push({test,expected,result});
  }
  check("Over time","89 minutes plus 10 in a 90 minute room");
  put(run,"C8",-15);
  check("Check minutes","negative minutes, no name");
  put(run,"C8",2);
  check("Check minutes","positive minutes, no name");
  put(run,"D8","Break");
  for (const minutes of [0, -1, 1.5, "abc", null]) {
    put(run,"C8",minutes);
    check("Check minutes","named break: " + minutes);
  }
  put(run,"D8",null);
  check("Over time","empty row");
  put(run,"E19","Host");
  check("Check minutes","partial last row");
  put(run,"E19",null);
  put(run,"C7",6);
  check("Fits","exact fit");
  put(today,"G2","ten");
  check("Set times","missing numeric pack-up");
  put(today,"G2",10);
  put(run,"C3",2.5);
  check("Check minutes","fractional first row");
  assert.deepEqual(failures,[]);
  assert.equal(book.worksheets.getItemAt(1).name,"Today");
  put(today,"A2",46386);
  put(today,"I2",46376);
  for(const [cell,n] of Object.entries({C2:40,D2:34,J2:2,K2:2})) put(today,cell,n);
  book.recalculate();
  assert.equal(get(today,"E2"),"Free to offer: 2");
  put(today,"D2",37);
  put(today,"D5","Crew");
  put(today,"G4","Done");
  book.recalculate();
  assert.equal(get(today,"E2"),"Stop - short by 1");
  assert.equal(get(today,"C5"),46376);
  assert.equal(get(today,"C6"),46377);
  assert.match(get(sheet("Start here"),"A4"),/Crew, 20 Dec 2026/);
  assert.equal(get(sheet("Start here"),"B13"),"1 of 14");
  console.log(file, "OK: time, seats, owners, dates and progress");
}
