import json, csv, hashlib, time, logging
from pathlib import Path
from datetime import datetime, timezone
from .llm_client import extract_registration, CONFIG
from .lookup_tool import lookup_vendor
from .decide import decide

for d in ["out/approved","out/rejected","out/errors","out/cache","logs","docs"]: Path(d).mkdir(parents=True,exist_ok=True)
logging.basicConfig(filename="logs/run.log",level=logging.INFO)

def main():
    files = sorted(Path("data/registrations").glob("*"))
    approved={}; summary=[]; total_req=total_in=total_out=0
    log_path=Path("logs/llm_calls.jsonl")
    for path in files:
        rid=path.stem; content=path.read_text(encoding="utf-8",errors="replace")
        prompt_version="extract_v2"
        key=hashlib.sha256((content+prompt_version).encode()).hexdigest(); cache=Path(f"out/cache/{key}.json")
        requests=0; tin=tout=0; cost=0.0
        try:
            if cache.exists(): extracted=json.loads(cache.read_text(encoding="utf-8")); usage={"input_tokens":0,"output_tokens":0,"latency_ms":0,"model":CONFIG["model"]}; cache_hit=True
            else:
                delay=60/max(1,int(CONFIG.get("requests_per_minute",20)))
                time.sleep(delay)
                extracted,usage=extract_registration(content,prompt_version); requests=1; cache_hit=False
                cache.write_text(json.dumps(extracted,ensure_ascii=False,indent=2),encoding="utf-8")
                tin=usage["input_tokens"]; tout=usage["output_tokens"]
                cost=(tin*CONFIG["input_price_per_million"]+tout*CONFIG["output_price_per_million"])/1_000_000
                with log_path.open("a",encoding="utf-8") as lf:
                    lf.write(json.dumps({"time":datetime.now().astimezone().isoformat(),"registration_id":rid,"step":"extract","model":usage["model"],"input_tokens":tin,"output_tokens":tout,"latency_ms":usage["latency_ms"],"attempt":1,"status":"success","cache_hit":cache_hit,"estimated_cost_usd":cost,"estimated_cost_egp":cost*CONFIG["usd_to_egp"]},ensure_ascii=False)+"\n")
            vm=lookup_vendor(extracted.get("tax_id"),extracted.get("iban"),extracted.get("legal_name"))
            decision,reasons,warnings,matches,supplier=decide(extracted,vm,approved)
            if decision=="approved" and supplier.get("tax_id"): approved[supplier["tax_id"]]=rid
            result={"registration_id":rid,"source_file":path.name,"decision":decision,"reasons":reasons,"warnings":warnings,"matches":matches,"supplier":supplier,"prompt_version":prompt_version,"model":CONFIG["model"],"processed_at":datetime.now().astimezone().isoformat()}
            (Path("out")/decision/f"{rid}.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
            summary.append([rid,path.name,decision,"|".join(reasons),"|".join(warnings),json.dumps(matches,ensure_ascii=False),requests,tin,tout,cost,cost*CONFIG["usd_to_egp"]])
            total_req+=requests; total_in+=tin; total_out+=tout
        except Exception as e:
            (Path("out/errors")/f"{rid}.txt").write_text(str(e),encoding="utf-8")
            logging.exception("Failed %s",rid)
            summary.append([rid,path.name,"error",str(e),"","",requests,tin,tout,cost,cost*CONFIG["usd_to_egp"]])
    with open("out/run_summary.csv","w",newline="",encoding="utf-8-sig") as f:
        w=csv.writer(f); w.writerow(["registration_id","source_file","decision","reasons","warnings","matches","requests","input_tokens","output_tokens","est_cost_usd","est_cost_egp"]); w.writerows(summary)
    print(f"Done. Requests={total_req}, input_tokens={total_in}, output_tokens={total_out}")
    print("Estimated costs use the prices configured in config.json; set real prices before reporting.")
if __name__=="__main__": main()
