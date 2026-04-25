export async function POST(req: Request) {
  const body = await req.json();

  const res = await fetch("http://100.25.219.26:8000/stream", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": "Bearer test-user"
    },
    body: JSON.stringify(body),
  });

  return new Response(res.body, {
    headers: {
      "Content-Type": "text/plain"
    }
  });
}