#!/usr/bin/env python3
"""Add live, photo-rich news feeds below the AZKTEK home-screen shortcuts."""
from pathlib import Path
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
main = root / "app/src/main/java/com/azktek/browser/MainActivity.kt"
if not main.exists():
    raise SystemExit(f"MainActivity not found: {main}")

source = main.read_text(encoding="utf-8")
if "AZKTEK_LIVE_NEWS_FEED" in source:
    print("Live news feed is already installed.")
    raise SystemExit(0)

marker = '      <div class="glow"></div>'
if marker not in source:
    raise SystemExit("Could not find home-screen insertion point in homeHtml().")

news = r"""
      <!-- AZKTEK_LIVE_NEWS_FEED -->
      <style>
      .az-news{margin:10px 0 28px;color:#f5f5f7}
      .az-news-head{display:flex;align-items:center;justify-content:space-between;margin:0 2px 12px}
      .az-news-title{font-size:19px;font-weight:700;letter-spacing:.2px}
      .az-news-live{font-size:10px;color:#e7c16e;border:1px solid #e7c16e66;border-radius:20px;padding:4px 8px;letter-spacing:.8px}
      .az-news-tabs{display:flex;gap:8px;overflow-x:auto;margin:0 0 13px;padding-bottom:3px;scrollbar-width:none}
      .az-news-tabs::-webkit-scrollbar{display:none}
      .az-news-tab{border:1px solid #ffffff25;background:#242329;color:#d8d5df;border-radius:22px;padding:8px 14px;font-size:12px;white-space:nowrap}
      .az-news-tab.active{background:#e4bd70;color:#17151a;border-color:#e4bd70;font-weight:700}
      .az-news-list{display:grid;grid-template-columns:1fr;gap:12px}
      .az-news-card{display:flex;gap:12px;min-height:104px;padding:9px;border-radius:16px;background:rgba(25,24,31,.78);border:1px solid #ffffff16;text-decoration:none;color:#f5f5f7;overflow:hidden}
      .az-news-photo{width:112px;min-width:112px;height:92px;border-radius:11px;object-fit:cover;background:linear-gradient(135deg,#37303f,#171923)}
      .az-news-copy{min-width:0;display:flex;flex-direction:column;justify-content:space-between;gap:7px}
      .az-news-source{font-size:10px;color:#e4bd70;text-transform:uppercase;letter-spacing:.6px}
      .az-news-headline{font-size:13px;line-height:1.4;font-weight:600;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
      .az-news-time{font-size:10px;color:#a8a5b0}
      .az-news-state{padding:18px 12px;text-align:center;color:#bdb9c5;font-size:12px;border-radius:14px;background:#24222b99}
      .az-news-retry{display:inline-block;margin-top:8px;color:#e4bd70;text-decoration:underline}
      @media(min-width:520px){.az-news-list{grid-template-columns:repeat(2,minmax(0,1fr))}.az-news-card{display:block}.az-news-photo{width:100%;height:125px;margin-bottom:8px}.az-news-copy{min-height:92px}}
      </style>
      <section class="az-news" id="az-news">
        <div class="az-news-head"><div class="az-news-title">Latest News</div><span class="az-news-live">● LIVE FEED</span></div>
        <div class="az-news-tabs">
          <button class="az-news-tab active" data-feed="bangladesh">Bangladesh</button>
          <button class="az-news-tab" data-feed="world">World</button>
          <button class="az-news-tab" data-feed="technology">Technology</button>
          <button class="az-news-tab" data-feed="sports">Sports</button>
        </div>
        <div class="az-news-list" id="az-news-list"><div class="az-news-state">Loading latest headlines…</div></div>
      </section>
      <script>
      (function(){
        var list=document.getElementById('az-news-list');
        var tabs=document.querySelectorAll('.az-news-tab');
        if(!list)return;
        var feeds={
          bangladesh:'https://news.google.com/rss/search?q=Bangladesh&hl=en-BD&gl=BD&ceid=BD:en',
          world:'https://news.google.com/rss/headlines/section/topic/WORLD?hl=en&gl=US&ceid=US:en',
          technology:'https://news.google.com/rss/headlines/section/topic/TECHNOLOGY?hl=en&gl=US&ceid=US:en',
          sports:'https://news.google.com/rss/headlines/section/topic/SPORTS?hl=en&gl=US&ceid=US:en'
        };
        var active='bangladesh';
        function safeText(v){var d=document.createElement('div');d.innerHTML=v||'';return (d.textContent||d.innerText||'').trim();}
        function imageFrom(item){
          if(item.thumbnail)return item.thumbnail;
          if(item.enclosure&&item.enclosure.link)return item.enclosure.link;
          var html=item.description||'';
          var match=html.match(/<img[^>]+src=["']([^"']+)["']/i);
          return match?match[1]:'';
        }
        function age(date){
          var t=Date.parse(date||'');
          if(!t)return 'Latest';
          var mins=Math.max(0,Math.floor((Date.now()-t)/60000));
          if(mins<60)return mins+' min ago';
          if(mins<1440)return Math.floor(mins/60)+' hr ago';
          return Math.floor(mins/1440)+' day ago';
        }
        function render(items){
          if(!items||!items.length){list.innerHTML='<div class="az-news-state">No headlines are available right now.</div>';return;}
          list.innerHTML='';
          items.slice(0,12).forEach(function(item){
            var a=document.createElement('a');a.className='az-news-card';a.href=item.link||'#';
            var img=document.createElement('img');img.className='az-news-photo';img.loading='lazy';img.alt='';
            var photo=imageFrom(item);
            if(photo){img.src=photo;img.onerror=function(){this.style.display='none';};}
            else{img.style.display='none';}
            var copy=document.createElement('div');copy.className='az-news-copy';
            var source=document.createElement('div');source.className='az-news-source';source.textContent=safeText(item.author||item.source||'News');
            var title=document.createElement('div');title.className='az-news-headline';title.textContent=safeText(item.title||'Untitled story');
            var time=document.createElement('div');time.className='az-news-time';time.textContent=age(item.pubDate);
            copy.appendChild(source);copy.appendChild(title);copy.appendChild(time);
            a.appendChild(img);a.appendChild(copy);
            a.addEventListener('click',function(e){if(!item.link){e.preventDefault();return;}});
            list.appendChild(a);
          });
        }
        function load(feed){
          active=feed;
          tabs.forEach(function(t){t.classList.toggle('active',t.getAttribute('data-feed')===feed);});
          list.innerHTML='<div class="az-news-state">Loading latest headlines…</div>';
          try{
            if(!window.AztekNews||!window.AztekNews.getNews)throw new Error('Native news service unavailable');
            var data=JSON.parse(window.AztekNews.getNews(feed));
            if(data.error)throw new Error(data.error);
            render(data.items||[]);
          }catch(error){
            var message=document.createElement('div');
            message.className='az-news-state';
            message.textContent='News could not load: '+(error.message||'Please try again.');
            list.innerHTML='';
            list.appendChild(message);
          }
        }
        tabs.forEach(function(t){t.addEventListener('click',function(){load(t.getAttribute('data-feed'));});});
        load(active);
      })();
      </script>
      <!-- /AZKTEK_LIVE_NEWS_FEED -->
"""

# Add a native Android RSS bridge. WebView JavaScript fetch() is subject to CORS.
bridge = r'''
private class NewsFeedBridge {
    @JavascriptInterface
    fun getNews(category: String): String {
        val feeds = mapOf(
            "bangladesh" to "https://news.google.com/rss/search?q=Bangladesh&hl=en-BD&gl=BD&ceid=BD:en",
            "world" to "https://news.google.com/rss/headlines/section/topic/WORLD?hl=en&gl=US&ceid=US:en",
            "technology" to "https://news.google.com/rss/headlines/section/topic/TECHNOLOGY?hl=en&gl=US&ceid=US:en",
            "sports" to "https://news.google.com/rss/headlines/section/topic/SPORTS?hl=en&gl=US&ceid=US:en"
        )
        val feedUrl = feeds[category] ?: feeds.getValue("bangladesh")
        var connection: HttpURLConnection? = null
        return try {
            connection = (URL(feedUrl).openConnection() as HttpURLConnection).apply {
                requestMethod = "GET"
                connectTimeout = 7000
                readTimeout = 7000
                setRequestProperty("User-Agent", "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36")
                setRequestProperty("Accept", "application/rss+xml, application/xml, text/xml, */*")
            }
            if (connection.responseCode !in 200..299) {
                return JSONObject().put("error", "News server returned HTTP " + connection.responseCode).toString()
            }
            val xml = connection.inputStream.bufferedReader(Charsets.UTF_8).use { it.readText() }
            val factory = DocumentBuilderFactory.newInstance()
            // Android XML parser implementations vary; unsupported hardening flags must not abort news loading.
            runCatching { factory.setFeature("http://apache.org/xml/features/disallow-doctype-decl", true) }
            runCatching { factory.setFeature("http://xml.org/sax/features/external-general-entities", false) }
            runCatching { factory.setFeature("http://xml.org/sax/features/external-parameter-entities", false) }
            runCatching { factory.setFeature("http://apache.org/xml/features/nonvalidating/load-external-dtd", false) }
            runCatching { factory.isXIncludeAware = false }
            runCatching { factory.isExpandEntityReferences = false }
            val document = factory.newDocumentBuilder().parse(ByteArrayInputStream(xml.toByteArray(Charsets.UTF_8)))
            val nodes = document.getElementsByTagName("item")
            val result = JSONArray()
            for (i in 0 until minOf(nodes.length, 10)) {
                val item = nodes.item(i) as? Element ?: continue
                fun value(tag: String): String {
                    val found = item.getElementsByTagName(tag)
                    return if (found.length > 0) found.item(0).textContent?.trim().orEmpty() else ""
                }
                var image = ""
                // Match RSS media tags by namespace/local name; prefixes vary between publishers.
                val descendants = item.getElementsByTagName("*")
                for (j in 0 until descendants.length) {
                    val element = descendants.item(j) as? Element ?: continue
                    val local = (element.localName ?: element.tagName.substringAfter(":")).lowercase()
                    if (local == "content" || local == "thumbnail" || local == "enclosure") {
                        val candidate = element.getAttribute("url").ifBlank { element.getAttribute("href") }
                        if (candidate.startsWith("https://") || candidate.startsWith("http://")) {
                            image = candidate
                            break
                        }
                    }
                }
                val description = value("description")
                val encoded = (0 until descendants.length).asSequence()
                    .mapNotNull { descendants.item(it) as? Element }
                    .firstOrNull { (it.localName ?: it.tagName.substringAfter(":")).lowercase() == "encoded" }
                    ?.textContent.orEmpty()
                if (image.isBlank()) {
                    val direct = value("image")
                    if (direct.startsWith("https://") || direct.startsWith("http://")) image = direct
                }
                if (image.isBlank()) {
                    val html = description + " " + encoded
                    val match = Regex("""<img[^>]+(?:src|data-src)=["']([^"']+)["']""", RegexOption.IGNORE_CASE).find(html)
                    image = match?.groupValues?.getOrNull(1).orEmpty()
                }
                val title = value("title")
                val articleLink = value("link")
                // Google News RSS often omits media:thumbnail/enclosure. Follow the article
                // redirect and read its Open Graph/Twitter image metadata as a fallback.
                if (image.isBlank() && articleLink.startsWith("http")) {
                    image = runCatching {
                        var pageConnection: HttpURLConnection? = null
                        try {
                            pageConnection = (URL(articleLink).openConnection() as HttpURLConnection).apply {
                                instanceFollowRedirects = true
                                connectTimeout = 4500
                                readTimeout = 4500
                                setRequestProperty("User-Agent", "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36")
                                setRequestProperty("Accept", "text/html,application/xhtml+xml")
                            }
                            if (pageConnection.responseCode !in 200..299) "" else {
                                val page = pageConnection.inputStream.bufferedReader(Charsets.UTF_8).use { it.readText().take(900_000) }
                                val metaTags = Regex("""<meta\\b[^>]*>""", RegexOption.IGNORE_CASE).findAll(page)
                                var candidate = ""
                                for (tag in metaTags) {
                                    val attrs = tag.value
                                    val property = Regex("""(?:property|name)\\s*=\\s*["']([^"']+)["']""", RegexOption.IGNORE_CASE).find(attrs)?.groupValues?.get(1)?.lowercase().orEmpty()
                                    if (property == "og:image" || property == "twitter:image" || property == "twitter:image:src") {
                                        candidate = Regex("""content\\s*=\\s*["']([^"']+)["']""", RegexOption.IGNORE_CASE).find(attrs)?.groupValues?.get(1).orEmpty()
                                        if (candidate.isNotBlank()) break
                                    }
                                }
                                if (candidate.isBlank()) {
                                    candidate = Regex("""<img[^>]+(?:src|data-src)=["']([^"']+)["']""", RegexOption.IGNORE_CASE).find(page)?.groupValues?.get(1).orEmpty()
                                }
                                candidate = candidate.replace("&amp;", "&").trim()
                                if (candidate.isBlank()) "" else URL(URL(pageConnection.url), candidate).toString()
                            }
                        } finally {
                            pageConnection?.disconnect()
                        }
                    }.getOrDefault("")
                }
                if (title.isNotBlank()) {
                    result.put(JSONObject()
                        .put("title", title)
                        .put("link", articleLink)
                        .put("pubDate", value("pubDate"))
                        .put("source", value("source"))
                        .put("thumbnail", image))
                }
            }
            JSONObject().put("items", result).toString()
        } catch (error: Exception) {
            JSONObject().put("error", error.message ?: "Unable to load news").toString()
        } finally {
            connection?.disconnect()
        }
    }
}
'''
main_source = main.read_text(encoding="utf-8")
if "private class NewsFeedBridge" not in main_source:
    main_source = main_source.replace(
        "import java.net.URLEncoder",
        "import java.net.URLEncoder\nimport android.webkit.JavascriptInterface\nimport org.json.JSONArray\nimport org.json.JSONObject\nimport org.w3c.dom.Element\nimport java.io.ByteArrayInputStream\nimport java.net.HttpURLConnection\nimport java.net.URL\nimport javax.xml.parsers.DocumentBuilderFactory",
        1
    )
    main_source = main_source.replace(
        'addJavascriptInterface(ImageTapBridge(), "AztekImageActions")',
        'addJavascriptInterface(ImageTapBridge(), "AztekImageActions")\n            addJavascriptInterface(NewsFeedBridge(), "AztekNews")',
        1
    )
    anchor = "    private fun homeHtml() = "
    if anchor not in main_source:
        raise SystemExit("Could not find MainActivity class insertion point for native news bridge.")
    main_source = main_source.replace(anchor, bridge + "\n" + anchor, 1)
    main.write_text(main_source, encoding="utf-8")
    source = main_source

source = source.replace(marker, news + "\n" + marker, 1)
main.write_text(source, encoding="utf-8")
print("Installed live Bangladesh, World, Technology and Sports news cards.")
