import {useState} from "react";
import API from "../api/api";

function AskBeforeCode({projectId}){
const [request,setRequest]=useState("");
const [plan,setPlan]=useState(null);
const [loading,setLoading]=useState(false);
const [error,setError]=useState("");


const analyze = async () => {
    if (!projectId) {
        alert("Please upload a repo first");
        return;
    }

    if (!request.trim()) {
        alert("Describe the change you want to make");
        return;
    }

    setLoading(true);
    setPlan(null);
    setError("");

    try {
        const res = await API.post("/plan/", {
            project_id: projectId,
            change_request: request
        });

        setPlan(res.data);

    } catch (err) {
        console.error("Planner API Error:", err);

        setError(
            err.response?.data?.detail ||
            err.response?.data?.error ||
            err.message ||
            "Something went wrong while analyzing the change."
        );

    } finally {
        setLoading(false);
    }
};


return (
<div>
<h2>Ask before you code</h2>
<textarea
placeholder="e.g. I want to add a payment gateway"
value={request}
onChange={e=>setRequest(e.target.value)}
/>
<div className="ask-row">
<button onClick={analyze} disabled={loading}>
{loading ? "Analyzing impact..." : "Analyze change"}
</button>
</div>

{plan && !plan.error && (
<div className="answer-block">
<p className="answer-label">Summary</p>
<p className="answer-text">{plan.summary}</p>

<p className="answer-label" style={{marginTop:"20px"}}>Risk Level</p>
<p className="answer-text">{plan.risk_level} — Complexity: {plan.complexity_score}/10</p>

<p className="answer-label" style={{marginTop:"20px"}}>
    Affected Files
</p>

{plan.affected_files?.map((f,i)=>(
    <p className="answer-text" key={i}>
        • <strong>{f.file}</strong> — {f.reason}
    </p>
))}

{plan.new_files_needed?.length > 0 && (
    <>
        <p className="answer-label" style={{marginTop:"20px"}}>
            New Files Needed
        </p>

        {plan.new_files_needed.map((f,i)=>(
            <p className="answer-text" key={i}>
                + <strong>{f.file}</strong> — {f.purpose}
            </p>
        ))}
    </>
)}

<p className="answer-label" style={{marginTop:"20px"}}>Required Changes</p>
{plan.required_changes?.map((c,i)=>(
<p className="answer-text" key={i}>{i+1}. {c}</p>
))}

<p className="answer-label" style={{marginTop:"20px"}}>Possible Breaking Points</p>
{plan.possible_breaking_points?.map((b,i)=>(
<p className="answer-text" key={i}>⚠ {b}</p>
))}
</div>
)}

{plan && plan.error && (
<div className="answer-block">
<p className="answer-text">⚠ {plan.error}</p>
</div>
)}
{error && (
    <div className="answer-block">
        <p className="answer-text" style={{color:"red"}}>
            ⚠ {error}
        </p>
    </div>
)}
</div>
)
}
export default AskBeforeCode;
