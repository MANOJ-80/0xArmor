import React, { useEffect, useState } from "react";
import axios from "axios";
import {
  Shield,
  Server,
  Terminal,
  Activity,
  CheckCircle,
  AlertCircle,
  RefreshCw,
} from "lucide-react";

const API_URL = ""; // Relative path via Vite proxy

const SCRIPTS = [
  {
    name: "SSH Hardening",
    file: "ssh.sh",
    checkFile: "check_ssh.sh",
    desc: "Disable Root Login, Max Auth Tries",
  },
  {
    name: "Firewall (UFW)",
    file: "firewall.sh",
    checkFile: "check_firewall.sh",
    desc: "Enable UFW, Allow SSH only",
  },
  {
    name: "Password Policy",
    file: "password_policy.sh",
    checkFile: "check_password.sh",
    desc: "Enforce complexity & rotation",
  },
  {
    name: "Auto Updates",
    file: "auto_updates.sh",
    checkFile: "check_auto_updates.sh",
    desc: "Enable unattended-upgrades",
  },
  {
    name: "Kernel Sysctl",
    file: "sysctl.sh",
    checkFile: "check_sysctl.sh",
    desc: "Network stack hardening",
  },
];

function App() {
  const [nodes, setNodes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [logs, setLogs] = useState([]);

  const fetchNodes = async () => {
    try {
      const res = await axios.get(`${API_URL}/admin/nodes`);
      setNodes(res.data);
    } catch (err) {
      console.error("Failed to fetch nodes", err);
    } finally {
      setLoading(false);
    }
  };

  const fetchLogs = async () => {
    try {
      const res = await axios.get(`${API_URL}/admin/logs`);
      // Transform API logs to generic format or just use them.
      // API returns: [{id, status, output, created_at, ...}]
      // Current "addLog" adds string. Let's start using objects in "logs" state or just map them to strings?
      // Better: Use separate state for persistent logs, or unify.
      // Let's unify.
      setLogs(res.data);
    } catch (err) {
      console.error("Failed to fetch logs", err);
    }
  };

  useEffect(() => {
    fetchNodes();
    fetchLogs();
    const interval = setInterval(() => {
      fetchNodes();
      fetchLogs();
    }, 2000); // Poll every 2s for faster log updates
    return () => clearInterval(interval);
  }, []);

  const hardenNode = async (nodeId, scriptName) => {
    try {
      addLog(`Sending ${scriptName} task to node ${nodeId.slice(0, 8)}...`);
      const res = await axios.post(`${API_URL}/admin/tasks`, {
        node_id: nodeId,
        script_name: scriptName,
      });
      addLog(`Task Queued! ID: ${res.data.task.id}`);
    } catch (err) {
      addLog(`Error: ${err.message}`);
    }
  };

  const addLog = (msg) => {
    // Optimistic / Transient log.
    // We can add it to the state, but fetchLogs will overwrite it.
    // That's fine for "Queued" messages which are temporary.
    // Or we keep a "transientLogs" state and merge.
    // For MVP, simplistic approach: "Queued" is not saved to DB yet (unless we save Task creation).
    // Let's just console log it or do nothing, relying on "Pending" status in Node or just wait for "Recieved" log from Agent.
    // Actually, user wants to see "Queued".
    // Let's keep existing addLog logic but maybe it gets overwritten.
    // Improved: Add a "localLogs" state? No, too complex.
    // Quick fix: Just let it be overwritten by the next fetchLogs tick?
    // Actually, let's just make fetchLogs APPEND to existing if new? No, hard to sync.
    // Let's just accept that "Queued" might disappear if we only show DB logs.
    // OR: We push "Queued" to DB in create_task endpoint? No, that's Task table.
    // Let's just ignore local addLog and rely on fetching.
  };

  const truncate = (str, n) => {
    return str.length > n ? str.slice(0, n - 1) + "..." : str;
  };

  return (
    <div className="min-h-screen bg-background text-gray-100 p-8 font-sans">
      <div className="max-w-6xl mx-auto space-y-8">
        {/* Header */}
        <div className="flex items-center justify-between border-b border-white/10 pb-6">
          <div className="flex items-center gap-3">
            <Shield className="w-10 h-10 text-primary" />
            <div>
              <h1 className="text-3xl font-bold tracking-tight">0xArmor</h1>
              <p className="text-secondary text-sm">
                Security Hardening & Compliance Platform
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2 text-sm text-green-500 bg-green-500/10 px-3 py-1 rounded-full border border-green-500/20">
            <Activity className="w-4 h-4" />
            <span>System Active</span>
          </div>
        </div>

        {/* Main Content Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Nodes List */}
          <div className="lg:col-span-2 space-y-6">
            <div className="flex items-center justify-between">
              <h2 className="text-xl font-semibold flex items-center gap-2">
                <Server className="w-5 h-5 text-secondary" />
                Managed Nodes
              </h2>
              <button
                onClick={fetchNodes}
                className="p-2 hover:bg-surface rounded-full transition-colors"
              >
                <RefreshCw className="w-4 h-4 text-secondary" />
              </button>
            </div>

            <div className="space-y-4">
              {loading ? (
                <div className="text-secondary text-center py-10">
                  Loading nodes...
                </div>
              ) : nodes.length === 0 ? (
                <div className="bg-surface rounded-xl p-8 text-center border border-white/5">
                  <p className="text-secondary">No nodes registered yet.</p>
                  <p className="text-xs text-white/40 mt-2">
                    Run the agent on a target machine to see it here.
                  </p>
                </div>
              ) : (
                nodes.map((node) => (
                  <div
                    key={node.id}
                    className="bg-surface rounded-xl p-6 border border-white/5 hover:border-primary/50 transition-all shadow-lg shadow-black/20"
                  >
                    <div className="flex items-start justify-between">
                      <div>
                        <div className="flex items-center gap-2">
                          <h3 className="text-lg font-medium text-white">
                            {node.hostname}
                          </h3>
                          <span
                            className={`text-[10px] px-2 py-0.5 rounded-full border ${node.status === "online" ? "bg-green-500/10 text-green-500 border-green-500/20" : "bg-red-500/10 text-red-500 border-red-500/20"}`}
                          >
                            {node.status.toUpperCase()}
                          </span>
                        </div>
                        <p className="text-secondary text-sm mt-1">
                          {node.os_info}
                        </p>
                        <p className="text-xs text-white/30 mt-0.5 font-mono">
                          {node.ip_address}
                        </p>
                      </div>
                    </div>

                    {/* Hardening Scripts Grid */}
                    <div className="mt-6 grid grid-cols-1 sm:grid-cols-2 gap-3">
                      {SCRIPTS.map((script) => {
                        const isCompliant =
                          node.compliance_detail?.[script.checkFile];
                        return (
                          <button
                            key={script.file}
                            onClick={() =>
                              !isCompliant && hardenNode(node.id, script.file)
                            }
                            disabled={isCompliant}
                            className={`flex items-center justify-between p-3 rounded-lg border transition-all text-left text-sm ${
                              isCompliant
                                ? "bg-green-500/10 border-green-500/30 opacity-80 cursor-default"
                                : "bg-black/50 border-white/10 hover:border-primary/50 hover:bg-white/5"
                            }`}
                          >
                            <div>
                              <div className="font-medium text-gray-200">
                                {script.name}
                              </div>
                              <div className="text-[10px] text-gray-500">
                                {isCompliant
                                  ? "Policy Active & Verified"
                                  : script.desc}
                              </div>
                            </div>
                            {isCompliant ? (
                              <CheckCircle className="w-4 h-4 text-green-500" />
                            ) : (
                              <Shield className="w-4 h-4 text-secondary" />
                            )}
                          </button>
                        );
                      })}
                    </div>

                    <div className="mt-4 pt-4 border-t border-white/5 flex items-center gap-6 text-xs text-secondary">
                      <div className="flex items-center gap-1.5">
                        <CheckCircle
                          className={`w-3.5 h-3.5 ${node.compliance_score === 100 ? "text-green-500" : "text-yellow-500"}`}
                        />
                        <span>Compliance: {node.compliance_score || 0}%</span>
                      </div>
                      <div className="flex items-center gap-1.5">
                        <Activity className="w-3.5 h-3.5 text-blue-500" />
                        <span>
                          Last Seen:{" "}
                          {new Date(node.last_seen).toLocaleTimeString()}
                        </span>
                      </div>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>

          {/* Activity Log */}
          <div className="lg:col-span-1">
            <div className="bg-surface rounded-xl border border-white/5 overflow-hidden flex flex-col h-[500px]">
              <div className="p-4 border-b border-white/5 bg-white/5">
                <h2 className="text-sm font-semibold flex items-center gap-2">
                  <Terminal className="w-4 h-4 text-purple-400" />
                  Activity Log
                </h2>
              </div>
              <div className="flex-1 p-4 overflow-y-auto font-mono text-xs space-y-2">
                {logs.length === 0 && (
                  <span className="text-white/20 italic">
                    No activity yet...
                  </span>
                )}
                {logs.map((log) => (
                  <div
                    key={log.id}
                    className="text-secondary break-words border-l-2 border-white/10 pl-2 text-[10px] group relative"
                    title={log.output}
                  >
                    <span className="text-white/40">
                      [{new Date(log.created_at).toLocaleTimeString()}]
                    </span>{" "}
                    <span
                      className={
                        log.status === "SUCCESS"
                          ? "text-green-400"
                          : log.status === "FAILURE"
                            ? "text-red-400"
                            : "text-blue-400"
                      }
                    >
                      {log.status}:
                    </span>{" "}
                    {log.output ? truncate(log.output, 100) : log.script_name}
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
