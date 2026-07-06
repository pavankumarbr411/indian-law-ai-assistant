// frontend/src/pages/Home.jsx
import { useState, useEffect } from "react";
import ChatBox from "../components/ChatBox";
import FileUpload from "../components/FileUpload";
//import CaseHistory from "../components/CaseHistory";
import DocumentDownload from "../components/DocumentDownload";
import { getCaseHistory, generateBailDoc } from "../api";

export default function Home() {
  const [history, setHistory] = useState([]);
  const [generatedDoc, setGeneratedDoc] = useState(null);

  // Fetch case history on page load
  //useEffect(() => {
    //const fetchHistory = async () => {
      //try {
        //const data = await getCaseHistory();
        //setHistory(data);
      //} catch (error) {
        //console.error("Failed to fetch case history:", error);
      //}
    //};
    //fetchHistory();
  //}, []);

  // Handle document generation
  const handleGenerateDoc = async (details) => {
    try {
      const result = await generateBailDoc(details);
      setGeneratedDoc(result.file);
    } catch (error) {
      console.error("Failed to generate document:", error);
    }
  };

  return (
    <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
      <div className="space-y-6 lg:col-span-2">
        <ChatBox />
        <FileUpload />
      </div>
      <div className="space-y-6">
        {/*<CaseHistory history={history} /> */}
        <DocumentDownload onGenerate={handleGenerateDoc} filePath={generatedDoc} />
      </div>
    </div>
  );
}