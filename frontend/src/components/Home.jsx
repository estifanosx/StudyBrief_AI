// import { useState } from "react";
// import Icon from "./Icons";
// import DashboardCards from "./DashboardCards";

// const actions = [
//   ["chat", "chat", "AI Tutor", "Ask questions about your study materials."],
//   ["upload", "upload", "Upload PDF", "Add your study documents."],
//   [
//     "quiz",
//     "brain",
//     "Create a Quiz",
//     "Test your understanding with AI-generated questions.",
//   ],
//   [
//     "documents",
//     "folder",
//     "My Documents",
//     "Browse your uploaded study materials.",
//   ],
// ];

// export default function Home({ name, documents, quizzes, onNavigate, onAsk }) {
//   const [text, setText] = useState("");

//   function submit(event) {
//     event.preventDefault();
//     if (!text.trim()) return;
//     onAsk(text.trim());
//     setText("");
//   }

//   return (
//     <div className="dash">
//       <header className="greeting">
//         <h2>Welcome back, {name}!</h2>
//         <p className="muted">Your personal AI-powered study workspace.</p>
//       </header>
//       <section className="hero">
//         <div>
//           <h2>Learn smarter with StudyBrief AI.</h2>
//           <p>
//             Your intelligent study companion. Upload your materials, explore
//             concepts, and test your knowledge with AI.
//           </p>
//           <button className="btn" onClick={() => onNavigate("upload")}>
//             <Icon name="upload" />
//             Upload Study Material
//           </button>
//         </div>
//         <span className="hero-art">
//           <Icon name="cap" size={72} />
//         </span>
//       </section>
//       <div className="actions">
//         {actions.map(([id, icon, title, description]) => (
//           <button
//             key={id}
//             className="panel action"
//             onClick={() => onNavigate(id)}
//           >
//             <span className="logo">
//               <Icon name={icon} />
//             </span>
//             <strong>{title}</strong>
//             <small>{description}</small>
//           </button>
//         ))}
//       </div>
//       <form className="composer-box" onSubmit={submit}>
//         <button
//           type="button"
//           className="attach"
//           aria-label="Upload a PDF"
//           title="Upload a PDF"
//           onClick={() => onNavigate("upload")}
//         >
//           <Icon name="clip" />
//         </button>
//         <input
//           value={text}
//           onChange={(e) => setText(e.target.value)}
//           placeholder="Ask anything about your study materials..."
//           aria-label="Ask the AI tutor"
//         />
//         <button className="btn send" aria-label="Send" disabled={!text.trim()}>
//           <Icon name="send" />
//         </button>
//       </form>
//       <DashboardCards
//         documents={documents}
//         quizzes={quizzes}
//         onNavigate={onNavigate}
//       />
//     </div>
//   );
// }


import { useState } from "react";
import Icon from "./Icons";
import DashboardCards from "./DashboardCards";

const actions = [
  ["chat", "chat", "AI Tutor", "Ask questions about your study materials."],
  ["upload", "upload", "Upload PDF", "Add your study documents."],
  [
    "quiz",
    "brain",
    "Create a Quiz",
    "Test your understanding with AI-generated questions.",
  ],
  [
    "documents",
    "folder",
    "My Documents",
    "Browse your uploaded study materials.",
  ],
];

export default function Home({ name, documents, quizzes, onNavigate, onAsk }) {
  const [text, setText] = useState("");

  function submit(event) {
    event.preventDefault();
    if (!text.trim()) return;
    onAsk(text.trim());
    setText("");
  }

  return (
    <div className="dash">
      <header className="greeting">
        <h2>Welcome back, {name}!</h2>
        <p className="muted">Your personal AI-powered study workspace.</p>
      </header>

      <section className="hero">
        <div className="hero-copy">
          <h2 className="hero-title">
            <span className="hero-line hero-line-one">Learn smarter.</span>
            <span className="hero-line hero-line-two">Study deeper.</span>
          </h2>

          <p className="hero-description">
            Your personal AI study companion. Turn lecture notes into
            understanding, practice, and progress.
          </p>

          <div className="hero-points">
            <span>Understand</span>
            <i />
            <span>Practice</span>
            <i />
            <span>Improve</span>
          </div>

          <button
            className="btn hero-button"
            onClick={() => onNavigate("upload")}
          >
            <Icon name="upload" />
            Upload Study Material
          </button>
        </div>

        <span className="hero-art">
          <Icon name="cap" size={72} />
        </span>
      </section>

      <div className="actions">
        {actions.map(([id, icon, title, description]) => (
          <button
            key={id}
            className="panel action"
            onClick={() => onNavigate(id)}
          >
            <span className="logo">
              <Icon name={icon} />
            </span>
            <strong>{title}</strong>
            <small>{description}</small>
          </button>
        ))}
      </div>

      <form className="composer-box" onSubmit={submit}>
        <button
          type="button"
          className="attach"
          aria-label="Upload a PDF"
          title="Upload a PDF"
          onClick={() => onNavigate("upload")}
        >
          <Icon name="clip" />
        </button>

        <input
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Ask anything about your study materials..."
          aria-label="Ask the AI tutor"
        />

        <button className="btn send" aria-label="Send" disabled={!text.trim()}>
          <Icon name="send" />
        </button>
      </form>

      <DashboardCards
        documents={documents}
        quizzes={quizzes}
        onNavigate={onNavigate}
      />
    </div>
  );
}
