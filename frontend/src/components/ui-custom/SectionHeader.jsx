// Section header used across pages — gives the editorial "Chapter" feel.
const SectionHeader = ({ chapter, eyebrow, title, lead, align = "left" }) => {
  return (
    <div className={`flex flex-col ${align === "center" ? "items-center text-center" : "items-start"}`}>
      <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-3 flex items-center gap-3">
        {chapter && <span className="text-bbm-sub">{chapter}</span>}
        <span className="inline-block w-6 h-px bg-bbm-brass" />
        <span>{eyebrow}</span>
      </div>
      <h2 className="font-serif text-4xl md:text-5xl lg:text-6xl leading-[1.02] text-bbm-text max-w-4xl">
        {title}
      </h2>
      {lead && (
        <p className="font-sans text-base md:text-lg text-bbm-sub mt-6 max-w-2xl leading-relaxed">
          {lead}
        </p>
      )}
    </div>
  );
};

export default SectionHeader;
