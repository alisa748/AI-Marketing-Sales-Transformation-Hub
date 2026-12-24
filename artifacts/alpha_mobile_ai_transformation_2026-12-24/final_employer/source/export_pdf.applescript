-- Run as: osascript <this-file> <absolute-repository-root>
on run argv
  if (count of argv) < 1 then error "Pass the absolute repository root as the first argument"
  set projectRoot to item 1 of argv
  set deliverableDir to projectRoot & "/artifacts/alpha_mobile_ai_transformation_2026-12-24/final_employer"
  set pptxFile to deliverableDir & "/deck.pptx"
  set pdfFile to deliverableDir & "/deck.pdf"

  tell application "Microsoft PowerPoint"
    activate
    open POSIX file pptxFile
    delay 3
    set pres to active presentation
    save pres in POSIX file pdfFile as save as PDF
    close pres saving no
  end tell
end run
