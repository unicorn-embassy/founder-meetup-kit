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
  const reg = sheet("Registrations");
  put(reg,"A2",40);
  for (const row of [8,27,47]) {
    put(reg,"B"+row,90);
    put(reg,"C"+row,80);
    put(reg,"D"+row,10);
  }
  function plan(inputs,expected) {
    for (const [cell,value] of Object.entries(inputs)) put(today,cell,value);
    book.recalculate();
    for (const [cell,value] of Object.entries(expected)) {
      const actual = get(today,cell);
      if (actual !== value) failures.push({inputs,cell,actual,value});
    }
  }
  plan({D2:80,J2:0,K2:0,I5:55,J5:"Standing"},
       {I9:0.5,J9:0.65,I11:40,J11:52,K11:12,E2:"4 more registrations"});
  const target = ["C3","E3","F3","G3","E8","F27","E47"].map(c=>get(reg,c));
  plan({I7:0.55},{I11:44,J11:52});
  plan({I7:0},{E2:"Check rates"});
  plan({I7:null,I5:0},{E2:"Check venue limit"});
  plan({I5:55,B2:"Workshop"},{E2:"Stop - short by 40"});
  plan({B2:"Meetup",D2:84},{E2:"Waitlist - 0 free",J11:55});
  plan({D2:85},{E2:"Stop - over by 1",J11:56});
  plan({D2:80,J7:0.7},{J11:56,E2:"Stop - over by 1"});
  plan({J7:0.4},{E2:"Check rates"});
  plan({J7:null,I5:null},{E2:"Set venue limit"});
  plan({I5:55,J2:3},{E2:"Waitlist - 0 free"});
  plan({J2:0,K2:5},{E2:"Stop - over by 1"});
  plan({K2:0,K5:"Paid",D2:40},{I11:32,J11:40,E2:"15 more registrations"});
  plan({B2:"Dinner"},{E2:"Waitlist - 0 free"});
  plan({D2:41,K5:"Free"},{E2:"Stop - short by 1"});
  plan({B2:"Meetup",J5:"Seated",I5:39,D2:40},{E2:"Stop - short by 1"});
  plan({D2:0},{E2:"Free to offer: 39"});
  plan({D2:null},{E2:"Fill C, D, J and K"});
  plan({D2:0,K5:"Paid",I7:null,J7:null},{I9:0.8,J9:1});
  assert.equal(get(reg,"B4"),1);
  put(reg,"C8",-1);
  put(reg,"C27","oops");
  put(reg,"C47",70.5);
  book.recalculate();
  for (const n of [8,27,47]) assert.equal(get(reg,"E"+n),"Check counts");
  assert.deepEqual(failures,[]);
  assert.deepEqual(target,[80,0,40,"Target fits",52,40,52]);
  console.log(file, "OK: time, seats, owners, dates, progress, turnout and waitlist");
}
