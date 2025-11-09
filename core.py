# core.py - command dispatcher and base classes
import ujson
import sys
import command

def dispatch(req_json):
    """Parse JSON request (dict), call handler, return response dict."""
    cmd_name = req_json.get("command")
    base_cmd = cmd_name
    sub_cmd = None
    if '.' in cmd_name:
        base_cmd = cmd_name.split('.')[0]
        sub_cmd = '.'.join(cmd_name.split('.')[1:])
    req_id = req_json.get("id")  # optional
    if not base_cmd:
        return _make_error(req_id, "missing_command")
    handler = command.get(base_cmd)
    if not handler:
        return _make_error(req_id, "unknown_command")
    try:
        message = req_json
        message["command"] = sub_cmd
        result = handler.run(message)
        resp = {"status": "ok", "result": result}
        if req_id is not None:
            resp["id"] = req_id
        return resp
    except Exception as e:
        print("Handler error:", str(e))
        return _make_error(req_id, "handler_exception", str(e))

def _make_error(req_id, err_code, msg=None):
    resp = {"status": "error", "error": err_code}
    if msg:
        resp["message"] = msg
    if req_id is not None:
        resp["id"] = req_id
    return resp

def serve_stream(stream_in, stream_out, buf_size=1024):
    """
    Read newline-delimited JSON lines from stream_in, write JSON responses to stream_out.
    stream_in: object with readline() -> bytes/str
    stream_out: object with write(str)
    """
    while True:
        try:
            line = stream_in.readline()
            if not line:
                # EOF or no data; small delay might be needed in some runtimes
                continue

            # ensure str
            if isinstance(line, bytes):
                line = line.decode().strip()
            else:
                line = line.strip()
            if not line:
                continue

            try:
                req = ujson.loads(line)
            except Exception as e:
                print("Parse error:", str(e))
                err = _make_error(None, "invalid input json", str(e))
                stream_out.write(ujson.dumps(err) + "\n")
                continue

            if isinstance(req, list):
                # Batch of requests
                responses = []
                for single_req in req:
                    resp = dispatch(single_req)
                    responses.append(resp)
                stream_out.write(ujson.dumps(responses) + "\n")
            else:
                resp = dispatch(req)
                stream_out.write(ujson.dumps(resp) + "\n")
        except Exception as e:
            print("Error:", str(e))
            stream_out.write(ujson.dumps(_make_error(None, f"serve_exception: {e}")) + "\n")

