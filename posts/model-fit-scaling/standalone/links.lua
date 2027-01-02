-- In the stand-alone build, a link to another part of the blog would lead nowhere.
-- Point it at the published page instead.
local blog = "https://project-delphi.github.io/ml-blog/"

function Link(link)
  local path = link.target:match("^%.%./%.%./(.+)$")
  if path then
    link.target = blog .. path:gsub("%.qmd", ".html"):gsub("%.ipynb", ".html")
  end
  return link
end
