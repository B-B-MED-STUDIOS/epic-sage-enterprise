import "@/App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { Toaster } from "sonner";
import Layout from "@/components/layout/Layout";
import Home from "@/pages/Home";
import Founder from "@/pages/Founder";
import Platforms from "@/pages/Platforms";
import Demos from "@/pages/Demos";
import Dossier from "@/pages/Dossier";
import Pilot from "@/pages/Pilot";
import UniForce from "@/pages/UniForce";

function App() {
  return (
    <div className="App bg-bbm-bg text-bbm-text min-h-screen">
      <BrowserRouter>
        <Layout>
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/founder" element={<Founder />} />
            <Route path="/platforms" element={<Platforms />} />
            <Route path="/demos" element={<Demos />} />
            <Route path="/dossier" element={<Dossier />} />
            <Route path="/pilot" element={<Pilot />} />
            <Route path="/uniforce" element={<UniForce />} />
          </Routes>
        </Layout>
      </BrowserRouter>
      <Toaster
        position="bottom-right"
        toastOptions={{
          style: {
            background: "#141210",
            color: "#FDFBF7",
            border: "1px solid #3E2723",
            borderRadius: 0,
            fontFamily: "JetBrains Mono, monospace",
            fontSize: 12,
            letterSpacing: "0.05em",
          },
        }}
      />
    </div>
  );
}

export default App;
