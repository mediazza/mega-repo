// Sends www.addicto.ca/... to addicto.ca/... (permanent redirect, path and query kept).
export default {
  fetch(req) {
    const u = new URL(req.url);
    u.hostname = 'addicto.ca';
    return Response.redirect(u.toString(), 301);
  },
};
