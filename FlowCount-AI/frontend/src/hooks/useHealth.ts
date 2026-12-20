import { useEffect, useState } from "react";
import { connected } from "@/services/health";
export function useHealth() {
  const [status, set] = useState("Checking connection");
  useEffect(() => {
    let active = true;
    async function check() {
      const ok = await connected();
      if (active) set(ok ? "Backend connected" : "Backend offline");
    }
    check();
    const id = setInterval(check, 15000);
    return () => {
      active = false;
      clearInterval(id);
    };
  }, []);
  return status;
}
