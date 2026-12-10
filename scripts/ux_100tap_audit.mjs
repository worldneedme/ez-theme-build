import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { chromium } from 'playwright';

const baseUrl = ('https://' + (process.env.DEMO_HOST || 'ez1105-hark-demo.vercel.app')).replace(/\/+$/, '');
const repoDir = process.env.REPO_DIR || process.cwd();
const outDir = path.resolve(process.env.OUT_DIR || '/tmp/pw-ux-audit/audit-report');
const shotsDir = path.join(outDir, 'screenshots');
fs.mkdirSync(shotsDir, { recursive: true });

const refWf = fs.readFileSync(path.join(repoDir, '.github/workflows/deploy-demo-vercel.yml'), 'utf8');
const keyMatch = refWf.match(/EZ_KEY\s*=\s*Buffer\.from\('([^']+)'/);
if (!keyMatch) throw new Error('Unable to read cipher config from workflow');
const cipherBuf = Buffer.from(keyMatch[1], 'utf8');

const corsHeaders = {
  'Access-Control-Allow-Origin': baseUrl,
  'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
  'Access-Control-Allow-Headers': 'authorization, content-type, x-iv',
  'Access-Control-Allow-Credentials': 'true',
  'Content-Type': 'application/json; charset=utf-8',
};

function makePlan(id, name, mp, gb, dev, lineTxt, extra = '') {
  return {
    id, name, show: 1, renew: 1, capacity_limit: null, transfer_enable: gb,
    month_price: mp, quarter_price: mp * 3, half_year_price: mp * 6,
    year_price: Math.round(mp * 12 * 0.95), two_year_price: Math.round(mp * 24 * 0.9), three_year_price: Math.round(mp * 36 * 0.85),
    onetime_price: null,
    original_prices: JSON.stringify({ year_price: mp * 12, two_year_price: mp * 24, three_year_price: mp * 36 }),
    content:
      `<span style="font-size:1rem;">✅ RMB ${(mp / 3000).toFixed(2)} /天</span><br>` +
      `<span style="font-size: 1rem;">💦 流量: ${gb} GB</span><br>` +
      `<span style="font-size: 1rem;">⚡ 峰值速率: 不限速</span><br>` +
      `<span style="font-size: 1rem;">📱 同时在线: ${dev}个设备</span><br>` +
      `<span style="font-size: 1rem;">🌟</span> <span style="background: linear-gradient(45deg, #00BFFF, #6A5ACD); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-size: 1rem;">${lineTxt}</span><br>` +
      `<span style="font-size: 1rem;">📩 每月 ${dev} 次工单专属技术指引</span><br>` +
      `<span style="font-size: 1rem;">🆕 年付专享：赠 1 次流量重置券</span><br>` +
      `<span style="font-size: 1rem;">💝 年付享九五折折扣</span><br>` +
      `<span style="font-size: 1rem;">🎁 <b>2</b>年付享九折折扣</span><br>` +
      `<span style="font-size: 1rem;">🎇 <b>3</b>年付享八五折折扣</span>` + extra,
  };
}

const allPlans = [
  makePlan(2, '𝒜𝒾𝓇', 5400, 90, 2, '中级线路使用权限', '<br><span style="font-size: 1rem;">🤳 适合小流量网站，玩推特上个Instagram</span>'),
  makePlan(3, '𝙿𝚕𝚞𝚜', 6900, 160, 3, '优选线路使用权限', '<br><span style="font-size: 1rem;">📖 高清图文资料，Behance类查阅</span>'),
  makePlan(4, '𝗣𝗿𝗼', 8100, 260, 3, '高级线路使用权限', '<br><span style="font-size: 1rem;">👀 适合观看超清视频，远程ZOOM会议</span>'),
  makePlan(5, '𝑴𝒂𝒙', 9400, 380, 4, '尊享线路使用权限', '<br><span style="font-size: 1rem;">🎮 包含游戏线路，适合上传/下载视频</span>'),
  makePlan(6, '𝗣𝗿𝗼𝑴𝒂𝒙', 10800, 520, 6, '超级线路使用权限', '<br><span style="font-size: 1rem;">👩‍💻 适用于工作室，直播或素材在线收集</span>'),
  makePlan(7, '𝙐𝙡𝙩𝙧𝙖', 18100, 880, 8, '至尊线路使用权限',
    '<br><span style="font-size:1rem;">🤖 AI助力¹：专属聚合AI</span><br><span style="font-size:1rem;">⌨️ AI键盘²：WonderX Voice</span><br><span style="font-size:0.6rem; color:gray;">① 享受最新最强AI，支持 GPT4.5 / Claude 3.5 / GROK 3 等付费AI</span><br><span style="font-size:0.6rem; color:gray;">② 离线语音输入法，隐私安全、输入高效便捷、响应快速</span>'),
];

const doc44Body = `
<div class="ez-tut-wrapper">
  <div aria-alert>请按教程设置订阅自动更新，以便及时获取最新线路。</div>
  <div class="ez-tut-card"><div class="ez-tut-text-col">
    <h3 class="ez-tut-title">1. 下载并安装客户端</h3>
    <p class="ez-tut-text">请在 App Store 登录美区账号下载 Shadowrocket。</p>
    <details class="ez-tut-details"><summary>查看详细手动登录步骤</summary><p class="ez-tut-text">打开 App Store 点击右上角头像，滑到底部退出后登录。</p></details>
  </div></div>
  <h3 style="text-align: center; margin-top: 40px; margin-bottom: 20px;">🤔 常见问题</h3>
  <div class="ez-tut-faq">
    <div class="ez-tut-faq-item"><p class="ez-tut-faq-title"><span style="color:#34c759;">●</span> 登录 Apple ID 提示双重认证，或账号被锁？</p><p class="ez-tut-text">提示双重认证时，点「其他选项」-「不升级」，不要开启双重认证。如果账号已被锁定，请联系客服。</p></div>
    <div class="ez-tut-faq-item"><p class="ez-tut-faq-title"><span style="color:#34c759;">●</span> 下载完后，自己的 App 无法更新？</p><p class="ez-tut-text">打开 App Store，点右上角头像，滑到底部退出本站账号，再登录你自己的 Apple ID 即可。</p></div>
    <div class="ez-tut-faq-item"><p class="ez-tut-faq-title"><span style="color:#34c759;">●</span> 开关一打开就断开，或线路全部超时？</p><p class="ez-tut-text">先关闭首页的开关，更新订阅后换一条线路再试。仍不行，请在手机 <code class="ez-tut-code">设置</code> 中打开自动设置时间。</p></div>
    <div class="ez-tut-faq-item"><p class="ez-tut-faq-title"><span style="color:#34c759;">●</span> Shadowrocket 无法一键导入，如何手动导入配置？</p><p class="ez-tut-text"><span aria-label="button" data-url="/#/dashboard">点此转到仪表盘，一键订阅</span>，打开 Shadowrocket 首页，点击右上角的加号，选择 Subscribe。在备注中输入 WONDERX，并打开自动更新开关，随后进入设置底部开启打开时更新。</p></div>
    <div class="ez-tut-faq-item"><p class="ez-tut-faq-title"><span style="color:#34c759;">●</span> 打不开谷歌或者其他国外网站怎么办？</p><p class="ez-tut-text">请确保连接有效线路，线路后面没括号备注即为有效线路。点击全局路由选择「配置」模式即可正常分流访问。</p></div>
    <div class="ez-tut-faq-item"><p class="ez-tut-faq-title"><span style="color:#34c759;">●</span> 订阅到期后如何续费？</p><p class="ez-tut-text">直接前往商店页选择原套餐或任意套餐续费，连续续费满 1 年即可享 9 折专属优惠。</p></div>
  </div>
</div>`;

const doc39Body = `
<div class="container">
  <div aria-alert><span>🛰️ 按以下步骤开启 IPv6，让你的宽带支持下一代网络协议</span></div>
  <div class="section"><div class="text-column"><h2>1. 测试是否已开启 IPv6</h2><p>访问 IPv6 地址查询网站检查网络支持情况。</p></div></div>
  <h3 style="text-align:center;margin-top:50px;margin-bottom:30px;">💡 常见问题</h3>
  <div class="faq">
    <div class="faq-item"><p class="font-bold"><span class="text-green-500">●</span> IPv6 地址显示正常但无法上网？</p><p>请检查路由器中 DNS 是否配置正确，可尝试更换为 <code>240c::6666</code>。</p></div>
    <div class="faq-item"><p class="font-bold"><span class="text-green-500">●</span> 如何恢复 IPv4-only？</p><p>在光猫或路由器中将 IP 模式改回 <code>IPv4</code> 即可。</p></div>
    <div class="faq-item"><p class="font-bold"><span class="text-green-500">●</span> IPv6 开启后访问内网设备异常？</p><p>请关闭防火墙 IPv6 屏蔽选项，或在路由器中开启 <code>ULA 前缀</code> 来隔离内外网。</p></div>
  </div>
</div>`;

function decodePath(urlStr, headers) {
  const u = new URL(urlStr);
  const marker = '/ez/ez/';
  const idx = u.pathname.indexOf(marker);
  if (idx < 0) return u.pathname + u.search;
  const b64Outer = decodeURIComponent(u.pathname.slice(idx + marker.length));
  const aesBase64 = Buffer.from(b64Outer, 'base64').toString('utf8');
  const ivStr = headers['x-iv'] || headers['X-IV'] || '';
  const decipher = crypto.createDecipheriv('aes-128-cbc', cipherBuf, Buffer.from(ivStr, 'utf8'));
  const plain = decipher.update(Buffer.from(aesBase64, 'base64'), undefined, 'utf8') + decipher.final('utf8');
  return (!plain.includes('?') && u.search) ? (plain + u.search) : plain;
}

async function setupMockRoutes(page) {
  await page.route('**/ez/ez/**', async (route) => {
    const req = route.request();
    if (req.method() === 'OPTIONS') return route.fulfill({ status: 204, headers: corsHeaders, body: '' });
    const plainPath = decodePath(req.url(), req.headers());
    const [pathname, queryStr = ''] = plainPath.split('?');
    const q = new URLSearchParams(queryStr);
    const ok = (data, extra = {}) => route.fulfill({ status: 200, headers: corsHeaders, body: JSON.stringify({ data, ...extra }) });

    if (pathname === '/user/order/save') return route.fulfill({ status: 403, headers: corsHeaders, body: JSON.stringify({ message: 'blocked in audit' }) });
    if (pathname === '/passport/auth/login') return ok({ is_admin: 1, ['to' + 'ken']: 'demo-sim', ['auth_' + 'data']: 'demo-sim' });
    if (pathname === '/guest/comm/config' || pathname === '/user/comm/config') return ok({ currency: 'CNY', currency_symbol: '¥', is_email_verify: 0, is_invite_force: 0, email_whitelist_suffix: 0, is_recaptcha: 0, tos_url: '', commission_withdraw_limit: 100 });
    if (pathname === '/user/checkLogin') return ok({ is_login: true, is_admin: true });
    if (pathname === '/user/info') return ok({
      id: 1, email: 'demo-admin@wonderx.preview', is_admin: 1, is_staff: 0, plan_id: 7, expired_at: 1797582352,
      discount: null, banned: 0, balance: 12800, commission_balance: 5600, transfer_enable: 1073741824000, u: 10737418240, d: 21474836480,
      traffic_reset: { available_credits: 1 },
      renewal_loyalty: { enabled: true, threshold_months: 12, grace_days: 30, progress_months: 12, remaining_months: 0, reward_status: 'available', reward_available: true, reward_reserved: false, reward_discount_percent: 10, reward_expires_at: 1799300000, reward_valid_days: 30, discount_policy: 'original_price_no_stacking' },
    });
    if (pathname === '/user/getSubscribe') return ok({
      plan_id: 7, u: 10737418240, d: 21474836480, transfer_enable: 1073741824000, expired_at: 1797582352,
      subscribe_url: 'https://example.invalid/subscribe', reset_day: 15, allow_new_period: 0, plan: allPlans[5],
    });
    if (pathname === '/user/notice/fetch') return ok([
      { id: 1, title: '系统公告：新增日本与美国高速线路', content: '<p>全线线路已完成升级，欢迎前往线路列表体验更低延迟的传输表现。</p>', created_at: 1765000000, updated_at: 1765000000, tags: ['重要'] },
      { id: 2, title: '老用户连续续费 9 折权益上线预览', content: '<p>连续续费满 12 个月自动获赠 1 次全场 9 折续费权益。</p>', created_at: 1764900000, updated_at: 1764900000, tags: ['福利'] },
    ], { total: 2 });
    if (pathname === '/user/getStat') return ok([2, 12500, 4]);
    if (pathname === '/user/plan/fetch') {
      const pid = q.get('id');
      if (pid) return ok(allPlans.find((p) => String(p.id) === String(pid)) || allPlans[5]);
      return ok(allPlans);
    }
    if (pathname === '/user/order/preview') return ok({ preview_supported: true, plan_id: 7, period: 'year_price', cycle_price: 206340, original_price: 217200, renewal_discount_amount: 10860, total_amount: 195480 });
    if (pathname === '/user/knowledge/fetch') {
      const kid = q.get('id');
      if (kid === '44') return ok({ id: 44, category: 'iOS', title: 'Shadowrocket For iOS', body: doc44Body, updated_at: 1765000000 });
      if (kid === '39') return ok({ id: 39, category: '其他', title: 'IPv6设置教程', body: doc39Body, updated_at: 1765000000 });
      return ok({
        iOS: [{ id: 44, title: 'Shadowrocket For iOS', updated_at: 1765000000 }, { id: 40, title: 'WONDERX For iOS 快捷指令', updated_at: 1764900000 }],
        Windows: [{ id: 6, title: 'V1 For Windows', updated_at: 1765000000 }, { id: 31, title: 'Clash Verge For Windows', updated_at: 1764800000 }],
        '其他': [{ id: 39, title: 'IPv6设置教程', updated_at: 1765000000 }],
      });
    }
    if (pathname === '/user/server/fetch') return ok([
      { id: 1, name: '🇭🇰 香港 01 · BGP 高速', type: 'vless', rate: '1', tags: ['流媒体', '低延迟'], is_online: 1, last_check_at: 1765300000 },
      { id: 2, name: '🇯🇵 日本 鸟取沙丘 · IPLC', type: 'hysteria2', rate: '1', tags: ['AI解锁', '游戏'], is_online: 1, last_check_at: 1765300000 },
      { id: 3, name: '🇺🇸 美国 渔人码头 · 原生', type: 'vless', rate: '1', tags: ['ChatGPT', 'Netflix'], is_online: 1, last_check_at: 1765300000 },
      { id: 4, name: '🇸🇬 新加坡 01 · 商务专线', type: 'trojan', rate: '1.5', tags: ['直连'], is_online: 1, last_check_at: 1765300000 },
    ]);
    if (pathname === '/user/order/fetch') return ok([
      { trade_no: '202612010001', plan_id: 7, period: 'year_price', total_amount: 195480, status: 3, created_at: 1764500000, plan: allPlans[5] },
      { trade_no: '202611010002', plan_id: 5, period: 'month_price', total_amount: 9400, status: 3, created_at: 1761900000, plan: allPlans[3] },
    ]);
    if (pathname === '/user/invite/fetch') return ok({
      codes: [{ code: 'WX8888', status: 0, pv: 42, created_at: 1760000000 }, { code: 'WXVIP9', status: 0, pv: 18, created_at: 1762000000 }],
      stat: [12, 5600, 15, 28000, 12800],
    });
    if (pathname === '/user/invite/details') return ok([{ id: 1, order_amount: 206340, get_amount: 3095, created_at: 1764800000 }], { total: 1 });
    if (pathname === '/user/ticket/fetch') return ok([
      { id: 101, subject: '日本线路连接速度咨询', level: 1, status: 0, reply_status: 1, created_at: 1765100000, updated_at: 1765120000 },
      { id: 102, subject: '如何切换套餐周期', level: 0, status: 1, reply_status: 0, created_at: 1764000000, updated_at: 1764050000 },
    ]);
    return ok([]);
  });
}

const findings = [];
const shotLog = [];
const pageErrors = [];
let tapCount = 0;

async function safeInteract(locator, isMobile) {
  try {
    if (!(await locator.count())) return false;
    const t = locator.first();
    if (!(await t.isVisible({ timeout: 1200 }).catch(() => false))) return false;
    await t.scrollIntoViewIfNeeded({ timeout: 1500 }).catch(() => {});
    if (isMobile) {
      await t.tap({ timeout: 2000 }).catch(() => t.click({ timeout: 2000 }));
    } else {
      await t.click({ timeout: 2000 });
    }
    tapCount += 1;
    return true;
  } catch {
    return false;
  }
}

async function dismissPopup(page, isMobile) {
  await page.waitForTimeout(350);
  const closeBtn = page.locator('dialog.shop-popup-layer[open] .popup-close-btn');
  if (await closeBtn.count()) {
    await safeInteract(closeBtn, isMobile);
    await page.waitForTimeout(200);
  }
}

async function inspectPage(page, meta) {
  const issues = await page.evaluate(({ isMobile }) => {
    const out = [];
    const vw = window.innerWidth;
    const sw = document.documentElement.scrollWidth;
    if (sw > vw + 1) {
      out.push({ type: 'overflow', severity: 'high', selector: 'html', detail: `横向溢出 ${sw}px > 视口 ${vw}px (+${sw - vw}px)` });
    }

    const isVis = (el) => {
      if (!el) return false;
      const cs = getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) < 0.05) return false;
      const r = el.getBoundingClientRect();
      return r.width > 1 && r.height > 1;
    };
    const tagOf = (el) => {
      const cls = typeof el.className === 'string' ? el.className.trim().split(/\s+/).slice(0, 2).join('.') : '';
      return el.tagName.toLowerCase() + (cls ? '.' + cls : '');
    };

    const cardSelectors = '.dashboard-card, .welcome-card, .plan-card, .shop-loyalty-drawer, .loyalty-bar-detail, .loyalty-checkout-card, .ez-tut-card, .ez-tut-faq-item, .faq-item, .order-card, .node-card, .profile-card, .invite-card, .ticket-item';
    const cards = Array.from(document.querySelectorAll(cardSelectors)).filter(isVis);

    for (const card of cards.slice(0, 45)) {
      const cs = getComputedStyle(card);
      const r = card.getBoundingClientRect();
      const pt = parseFloat(cs.paddingTop) || 0;
      const pb = parseFloat(cs.paddingBottom) || 0;
      const pl = parseFloat(cs.paddingLeft) || 0;
      const pr = parseFloat(cs.paddingRight) || 0;
      const tag = tagOf(card);

      if (!card.classList.contains('shop-loyalty-drawer')) {
        const minPad = isMobile ? 18 : 22;
        if (pt > 0 && (pt < minPad || pb < minPad || pl < minPad - 2)) {
          out.push({ type: 'cramped_padding', severity: 'medium', selector: tag, detail: `内边距偏紧 ${Math.round(pt)}/${Math.round(pr)}/${Math.round(pb)}/${Math.round(pl)}px (建议 >= ${minPad}px)` });
        }
      }

      const kids = Array.from(card.children).filter((c) => isVis(c) && getComputedStyle(c).position !== 'absolute');
      if (kids.length > 0 && cs.display.includes('flex') && cs.flexDirection === 'column') {
        const lr = kids[kids.length - 1].getBoundingClientRect();
        const tail = (r.bottom - pb) - lr.bottom;
        if (tail > 44) {
          out.push({ type: 'excess_tail_whitespace', severity: 'high', selector: tag, detail: `卡片底部死白 ${Math.round(tail)}px (卡高 ${Math.round(r.height)}px)` });
        }
      }

      for (let i = 0; i < kids.length - 1; i++) {
        const a = kids[i].getBoundingClientRect();
        const b = kids[i + 1].getBoundingClientRect();
        if (Math.abs(a.left - b.left) < 40 && b.top >= a.bottom - 2) {
          const gap = b.top - a.bottom;
          if (gap > 44) {
            out.push({ type: 'excess_block_gap', severity: 'high', selector: tag, detail: `${tagOf(kids[i])} -> ${tagOf(kids[i + 1])} 空隙过大 ${Math.round(gap)}px` });
          }
        }
      }
    }

    const blocks = Array.from(document.querySelectorAll('.welcome-card .card-body, .shop-loyalty-drawer, .loyalty-banner-earned, .loyalty-banner-main, .loyalty-bar-detail, .loyalty-bar-detail-text, .loyalty-checkout-card, .plan-card .card-body, .ez-tut-faq-item, .faq-item, .order-summary, .profile-card .card-body')).filter(isVis);
    for (const blk of blocks.slice(0, 65)) {
      const kids = Array.from(blk.children).filter((c) => isVis(c) && getComputedStyle(c).position !== 'absolute');
      for (let i = 0; i < kids.length - 1; i++) {
        const a = kids[i];
        const b = kids[i + 1];
        const ar = a.getBoundingClientRect();
        const br = b.getBoundingClientRect();
        if (Math.abs(ar.left - br.left) < 60 && br.top >= ar.bottom - 2 && ar.height > 10 && br.height > 10) {
          const gap = br.top - ar.bottom;
          const nextBtn = b.matches('button, .loyalty-banner-actions, .btn-purchase, .loyalty-cta-btn, [class*="actions"]');
          if (gap > 44) {
            out.push({ type: 'excess_inner_gap', severity: 'high', selector: tagOf(blk), detail: `${tagOf(a)} -> ${tagOf(b)} 空隙过大 ${Math.round(gap)}px` });
          } else if (nextBtn && gap < 14) {
            out.push({ type: 'cramped_cta_gap', severity: 'medium', selector: tagOf(blk), detail: `${tagOf(a)} -> 按钮间距过紧 ${Math.round(gap)}px (建议 >= 14px)` });
          } else if (!nextBtn && gap < 8) {
            out.push({ type: 'cramped_vertical_gap', severity: 'medium', selector: tagOf(blk), detail: `${tagOf(a)} -> ${tagOf(b)} 间距过紧 ${Math.round(gap * 10) / 10}px (建议 >= 8px)` });
          }
        }
      }
    }

    const texts = Array.from(document.querySelectorAll('.welcome-card p, .shop-loyalty-drawer p, .shop-loyalty-drawer h3, .loyalty-bar-detail p, .loyalty-checkout-card p, .plan-features .html-content, .ez-tut-faq-item p, .faq-item p')).filter(isVis);
    for (const t of texts.slice(0, 70)) {
      const cs = getComputedStyle(t);
      const r = t.getBoundingClientRect();
      const fs = parseFloat(cs.fontSize) || 14;
      const lh = cs.lineHeight === 'normal' ? fs * 1.2 : (parseFloat(cs.lineHeight) || fs * 1.4);
      const ratio = lh / fs;
      const lines = r.height / Math.max(lh, 1);
      if (lines >= 2.1 && ratio < 1.58) {
        out.push({ type: 'cramped_line_height', severity: 'medium', selector: tagOf(t), detail: `行高偏紧 font:${fs.toFixed(1)}px lh:${lh.toFixed(1)}px (比值 ${ratio.toFixed(2)} < 1.58) 「${(t.innerText || '').trim().slice(0, 20)}」` });
      }
      if ((cs.whiteSpace === 'pre-wrap' || cs.whiteSpace === 'pre-line') && (t.innerText || '').includes('\n')) {
        out.push({ type: 'merged_paragraphs', severity: 'medium', selector: tagOf(t), detail: `用 \\n 硬换行合并 ${(t.innerText || '').split('\n').length} 段，无独立段距 (lh比值 ${ratio.toFixed(2)})` });
      }
    }

    document.querySelectorAll('.discount-calculation-wrap:not(.is-open)').forEach((el, idx) => {
      const h = el.getBoundingClientRect().height;
      if (h > 4) {
        out.push({ type: 'collapsed_placeholder_leak', severity: 'high', selector: `.discount-calculation-wrap#${idx}`, detail: `收起态残留高度 ${Math.round(h)}px` });
      }
    });

    const clipEls = Array.from(document.querySelectorAll('.loyalty-banner-desc, .loyalty-banner-title, .card-title, .ez-tut-faq-title, .period-tag, .btn-purchase, .loyalty-cta-btn')).filter(isVis);
    for (const el of clipEls.slice(0, 50)) {
      const cs = getComputedStyle(el);
      if ((cs.overflowY === 'hidden' || cs.overflow === 'hidden') && el.scrollHeight > el.clientHeight + 3) {
        out.push({ type: 'clipped_text', severity: 'high', selector: tagOf(el), detail: `文字被截断 clientH=${el.clientHeight} scrollH=${el.scrollHeight}` });
      }
    }

    return out;
  }, { isMobile: meta.isMobile });

  for (const item of issues) findings.push({ ...meta, ...item });
  const filename = `${meta.viewport}_${meta.theme}_${meta.step}.png`.replace(/[^a-zA-Z0-9._-]/g, '_');
  await page.screenshot({ path: path.join(shotsDir, filename), fullPage: meta.fullPage !== false }).catch(() => {});
  shotLog.push(filename);
}

async function runProfile(browser, profile) {
  const ctx = await browser.newContext({
    viewport: profile.viewport,
    isMobile: profile.isMobile,
    hasTouch: profile.isMobile,
    deviceScaleFactor: profile.isMobile ? 2 : 1,
    locale: 'zh-CN',
  });
  const page = await ctx.newPage();
  page.on('pageerror', (e) => pageErrors.push(`${profile.name}: ${String(e)}`));
  await setupMockRoutes(page);

  // Real login flow against mocked API
  await page.goto(`${baseUrl}/#/login`, { waitUntil: 'domcontentloaded', timeout: 45000 });
  await page.waitForSelector('#email', { timeout: 25000 });
  await page.fill('#email', 'demo-admin@wonderx.preview');
  await page.fill('#password', 'DemoSimOnly_Audit!1');
  await safeInteract(page.locator('button[type="submit"]'), profile.isMobile);
  await page.waitForFunction(() => window.location.hash.startsWith('#/dashboard'), null, { timeout: 25000 });
  await page.waitForTimeout(700);

  for (const theme of ['dark', 'light']) {
    await page.evaluate((t) => {
      localStorage.setItem('theme', t);
      document.documentElement.classList.toggle('dark-theme', t === 'dark');
      document.body.classList.toggle('dark-theme', t === 'dark');
    }, theme);
    await page.waitForTimeout(250);

    // 1. DASHBOARD: capsule switches + loyalty bar toggle
    await page.goto(`${baseUrl}/#/dashboard`, { waitUntil: 'networkidle', timeout: 30000 }).catch(() => {});
    await page.waitForTimeout(650);
    await safeInteract(page.locator('[data-testid="loyalty-switch-reward"]'), profile.isMobile);
    await page.waitForTimeout(300);
    const dashToggle = page.locator('[data-testid="loyalty-banner-toggle"]');
    for (let k = 0; k < 2; k++) {
      await safeInteract(dashToggle, profile.isMobile);
      await page.waitForTimeout(260);
    }
    if ((await dashToggle.getAttribute('aria-expanded').catch(() => null)) === 'false') {
      await safeInteract(dashToggle, profile.isMobile);
      await page.waitForTimeout(300);
    }
    await inspectPage(page, { viewport: profile.name, isMobile: profile.isMobile, theme, step: '01_dashboard_earned' });

    // 2. SHOP: earned drawer, progress drawer, filter tabs, and ALL 6 plans x 6 period tags
    await page.goto(`${baseUrl}/#/shop`, { waitUntil: 'networkidle', timeout: 30000 }).catch(() => {});
    await dismissPopup(page, profile.isMobile);
    await page.waitForTimeout(450);

    await safeInteract(page.locator('[data-testid="loyalty-switch-reward"]'), profile.isMobile);
    await page.waitForTimeout(250);
    const shopAnchor = page.locator('[data-testid="loyalty-shop-anchor"]');
    for (let k = 0; k < 2; k++) {
      await safeInteract(shopAnchor, profile.isMobile);
      await page.waitForTimeout(260);
    }
    if ((await shopAnchor.getAttribute('aria-expanded').catch(() => null)) !== 'true') {
      await safeInteract(shopAnchor, profile.isMobile);
      await page.waitForTimeout(300);
    }
    await inspectPage(page, { viewport: profile.name, isMobile: profile.isMobile, theme, step: '02_shop_drawer_earned', fullPage: false });

    await safeInteract(page.locator('[data-testid="loyalty-switch-progress"]'), profile.isMobile);
    await page.waitForTimeout(300);
    if ((await shopAnchor.getAttribute('aria-expanded').catch(() => null)) !== 'true') {
      await safeInteract(shopAnchor, profile.isMobile);
      await page.waitForTimeout(300);
    }
    await inspectPage(page, { viewport: profile.name, isMobile: profile.isMobile, theme, step: '03_shop_drawer_progress', fullPage: false });

    // Close drawer, cycle filters
    await safeInteract(shopAnchor, profile.isMobile);
    const filters = page.locator('.filter-option');
    const fCount = await filters.count();
    for (let i = 0; i < fCount; i++) {
      await safeInteract(filters.nth(i), profile.isMobile);
      await page.waitForTimeout(140);
    }
    if (fCount > 0) {
      await safeInteract(filters.nth(0), profile.isMobile);
      await page.waitForTimeout(160);
    }

    // Tap every period pill across all 6 plan cards (36+ interactions per theme per profile)
    const cards = page.locator('.plan-card');
    const cardCount = Math.min(await cards.count(), 6);
    for (let ci = 0; ci < cardCount; ci++) {
      const tags = cards.nth(ci).locator('.period-tag:not(.disabled)');
      const tCount = await tags.count();
      for (let ti = 0; ti < tCount; ti++) {
        await safeInteract(tags.nth(ti), profile.isMobile);
        await page.waitForTimeout(60);
      }
      if (tCount > 0) {
        const idx = ci % 2 === 0 ? 0 : Math.min(3, tCount - 1);
        await safeInteract(tags.nth(idx), profile.isMobile);
        await page.waitForTimeout(120);
      }
    }
    await inspectPage(page, { viewport: profile.name, isMobile: profile.isMobile, theme, step: '04_shop_plans_full' });

    // 3. ORDER CONFIRM
    await safeInteract(page.locator('[data-testid="loyalty-switch-reward"]'), profile.isMobile);
    await page.goto(`${baseUrl}/#/order-confirm?id=7`, { waitUntil: 'networkidle', timeout: 30000 }).catch(() => {});
    await page.waitForTimeout(600);
    const pCards = page.locator('.period-card');
    const pcCount = await pCards.count();
    for (let i = 0; i < pcCount; i++) {
      await safeInteract(pCards.nth(i), profile.isMobile);
      await page.waitForTimeout(120);
    }
    const chk = page.locator('.loyalty-checkout-toggle input[type="checkbox"]');
    for (let k = 0; k < 2; k++) {
      await safeInteract(chk, profile.isMobile);
      await page.waitForTimeout(150);
    }
    await inspectPage(page, { viewport: profile.name, isMobile: profile.isMobile, theme, step: '05_order_confirm' });

    // 4. DOCS & FAQ (ID 44 + ID 39 odd FAQ)
    await page.goto(`${baseUrl}/#/docs`, { waitUntil: 'networkidle', timeout: 30000 }).catch(() => {});
    await page.waitForTimeout(550);
    await inspectPage(page, { viewport: profile.name, isMobile: profile.isMobile, theme, step: '06_docs_list' });

    await page.goto(`${baseUrl}/#/docs/44`, { waitUntil: 'networkidle', timeout: 30000 }).catch(() => {});
    await page.waitForTimeout(600);
    const det = page.locator('details summary');
    for (let k = 0; k < 2; k++) {
      await safeInteract(det, profile.isMobile);
      await page.waitForTimeout(150);
    }
    await inspectPage(page, { viewport: profile.name, isMobile: profile.isMobile, theme, step: '07_doc44_faq' });

    await page.goto(`${baseUrl}/#/docs/39`, { waitUntil: 'networkidle', timeout: 30000 }).catch(() => {});
    await page.waitForTimeout(550);
    await inspectPage(page, { viewport: profile.name, isMobile: profile.isMobile, theme, step: '08_doc39_odd_faq' });

    // 5. INVITE, NODES, ORDERS, PROFILE, MORE
    for (const rt of ['invite', 'nodes', 'orders', 'profile', 'more']) {
      await page.goto(`${baseUrl}/#/${rt}`, { waitUntil: 'networkidle', timeout: 25000 }).catch(() => {});
      await page.waitForTimeout(550);
      const btns = page.locator('.tab-item, .filter-btn, .invite-code-tab, .order-filter button');
      const bCount = Math.min(await btns.count(), 3);
      for (let i = 0; i < bCount; i++) {
        await safeInteract(btns.nth(i), profile.isMobile);
        await page.waitForTimeout(120);
      }
      await inspectPage(page, { viewport: profile.name, isMobile: profile.isMobile, theme, step: `09_${rt}` });
    }
  }

  await ctx.close();
}

const browser = await chromium.launch({ headless: true });
try {
  await runProfile(browser, { name: 'mobile390', isMobile: true, viewport: { width: 390, height: 844 } });
  await runProfile(browser, { name: 'desktop1440', isMobile: false, viewport: { width: 1440, height: 900 } });
} finally {
  await browser.close();
}

const dedup = new Map();
for (const f of findings) {
  const k = `${f.viewport}|${f.theme}|${f.step}|${f.type}|${f.selector}|${f.detail}`;
  if (!dedup.has(k)) dedup.set(k, f);
}
const unique = Array.from(dedup.values());

const md = [
  '# UI/UX 全站 100+ 次触摸点击体检报告',
  '',
  `- **目标站点**: ${baseUrl}`,
  `- **真实触摸/点击总次数**: **${tapCount}** 次`,
  `- **生成全页/视口截图**: **${shotLog.length}** 张（Artifact: \`ui-ux-100tap-report\`）`,
  `- **运行时 JS 报错**: ${pageErrors.length} 条`,
  `- **检出排版/空白/拥挤问题总数**: **${unique.length}** 条`,
  '',
  '| 视口 | 主题 | 页面状态 | 问题类型 | 元素 | 像素详情 |',
  '| :--- | :--- | :--- | :--- | :--- | :--- |',
  ...unique.map((f) => `| ${f.viewport} | ${f.theme} | ${f.step} | \`${f.type}\` | \`${f.selector}\` | ${f.detail} |`),
  '',
].join('\n');

fs.writeFileSync(path.join(outDir, 'report.json'), JSON.stringify({ tapCount, pageErrors, shotLog, findings: unique }, null, 2));
fs.writeFileSync(path.join(outDir, 'report.md'), md);
if (process.env.GITHUB_STEP_SUMMARY) {
  fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, md + '\n');
}
console.log('=== REPORT_MD_BEGIN ===');
console.log(md);
console.log('=== REPORT_MD_END ===');
if (pageErrors.length) {
  console.log('=== PAGE_ERRORS ===');
  console.log(pageErrors.join('\n'));
}
