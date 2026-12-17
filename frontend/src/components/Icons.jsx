// Lucide-style inline icons, so no icon library is needed.
const paths = {
  spark: "M12 3l2 6 6 2-6 2-2 6-2-6-6-2 6-2z",
  chat: "M21 15a2 2 0 0 1-2 2H8l-5 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z",
  file: "M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9zM14 3v6h6M8 13h8M8 17h5",
  upload: "M12 16V4M7 9l5-5 5 5M4 17v3h16v-3",
  logout: "M9 21H4V3h5M16 17l5-5-5-5M21 12H9",
  send: "M12 19V5M5 12l7-7 7 7",
  quiz: "M9 11l3 3 8-8M20 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h11",
  menu: "M4 6h16M4 12h16M4 18h16",
};

export default function Icon({ name, size = 18 }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d={paths[name]} />
    </svg>
  );
}
