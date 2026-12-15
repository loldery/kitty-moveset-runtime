-- Kitty Loader 5.8.3 | remoto primeiro com SHA256 fixado; arquivos locais e cache como alternativas.
-- Use "local_first", "remote_first" ou "local_only". Cache sempre vem por ultimo.
local PRIORITY_MODE = "remote_first"
local REMOTE_URL = "https://raw.githubusercontent.com/loldery/kitty-moveset-runtime/3c59d33de484dc7342c6b756ab83cd16a5012e25/main.lua"
-- SHA256 do main 5.8.3 que acompanha este loader; atualize o pin se editar o main.
local EXPECTED_SHA256 = "065c753658685299965d82323265e2529c70d1f3b841e4d343e6fe586c0245b4"
local LOCAL_FILES = {
    "Kitty/Kitty_Moveset_v5_8_3.lua",
    "Kitty_Moveset_v5_8_3.lua",
}
local CACHE_FILE = "Kitty/Kitty_Moveset_v5_8_3.cache.lua"
local CALLER_OPTIONS = ...

-- KITTY_TEST_BEGIN loader_core
-- O nucleo recebe APIs como dependencias para testes isolados, sem executar o moveset.
local function KittyLoaderRun(config, deps)
    -- Only the explicit media key is forwarded, in memory. It never joins a request for code.
    local runtimeOptions = {}
    local suppliedKey = type(config.runtimeOptions)=="table" and rawget(config.runtimeOptions,"mediaApiKey") or nil
    if type(suppliedKey)=="string" and #suppliedKey>0 and #suppliedKey<=8192 and not suppliedKey:find("[^\33-\126]") then
        runtimeOptions.mediaApiKey=suppliedKey
    else suppliedKey=nil end
    local report = {version="5.8.3", priority=config.priority, attempts={}, executed=false,
        hashProvider={status="unavailable"}, cache={status="not_attempted"}}
    local function note(message)
        if type(deps.log)=="function" then pcall(deps.log, "[Kitty Loader] "..message) end
    end
    local function fail(status, message)
        report.status=status
        return {ok=false, status=status, message=message, report=report}
    end
    local function textError(value)
        local printable,message=pcall(tostring,value)
        if not printable then message="runtime_error_unprintable" end
        if suppliedKey then message=message:gsub((suppliedKey:gsub("(%W)","%%%1")),"[redacted]") end
        return message:gsub("[%z\1-\31\127]", " "):sub(1,300)
    end
    local function hexBytes(value)
        local out={}
        for i=1,#value do out[i]=string.format("%02x",value:byte(i)) end
        return table.concat(out)
    end
    local function normalizeHash(value)
        if type(value)~="string" then return nil end
        if #value==64 and value:match("^%x+$") then return value:lower() end
        if #value==32 then return hexBytes(value) end
        return nil
    end
    local function relativePath(value)
        if type(value)~="string" or value=="" or #value>512 then return false end
        if value:find("[%z\1-\31\127\\:]") or value:sub(1,1)=="/" or value:sub(-1)=="/"
            or value:find("//",1,true) then return false end
        for part in value:gmatch("[^/]+") do if part=="." or part==".." then return false end end
        return true
    end
    local function remoteHost(value)
        if type(value)~="string" or #value>4096 or value:find("[%z\1-\32\127\\]") then return nil end
        local host,tail=value:match("^https://([^/]+)(/.*)$")
        if not host or not host:match("^[%w%.%-]+$") or host:find("..",1,true)
            or host:sub(1,1)=="." or host:sub(-1)=="." or tail:find("#",1,true) then return nil end
        for label in host:gmatch("[^.]+") do
            if not label:match("^[%w][%w%-]*[%w]$") and not label:match("^[%w]$") then return nil end
        end
        return host:lower()
    end
    if config.priority~="local_first" and config.priority~="remote_first" and config.priority~="local_only" then
        return fail("invalid_priority", "PRIORITY_MODE deve ser local_first, remote_first ou local_only.")
    end
    if type(deps.compile)~="function" then
        return fail("compiler_unavailable", "loadstring nao esta disponivel; nenhum candidato foi executado.")
    end
    local minBytes=config.minBytes or 50000
    local maxBytes=config.maxBytes or 10*1024*1024
    local header="-- Kitty Moveset Studio v5.8.3"
    local expected=type(config.expectedSha256)=="string" and config.expectedSha256:lower() or ""
    local pinConfigured=#expected==64 and expected:match("^%x+$")~=nil
    report.pinConfigured=pinConfigured
    local hashReady=false
    if type(deps.hash)=="function" then
        local ok,value=pcall(deps.hash,"abc","sha256")
        if ok and normalizeHash(value)=="ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad" then
            hashReady=true; report.hashProvider.status="self_test_passed"
        else
            report.hashProvider.status=ok and "self_test_failed" or "self_test_error"
            note("SHA256 indisponivel: o provider nao confirmou o vetor abc; .lua local pode funcionar sem hash.")
        end
    else
        note("crypt.hash ausente: .lua local pode funcionar sem hash; remoto e cache ficam bloqueados.")
    end
    local candidates={}
    local function addLocals()
        for _,path in ipairs(config.localFiles or {}) do candidates[#candidates+1]={kind="local",path=path} end
    end
    local function addRemote()
        if type(config.remoteUrl)=="string" and config.remoteUrl~="" then
            candidates[#candidates+1]={kind="remote",url=config.remoteUrl}
        end
    end
    if config.priority=="remote_first" then addRemote();addLocals()
    else addLocals();if config.priority~="local_only" then addRemote() end end
    if config.cacheFile then candidates[#candidates+1]={kind="cache",path=config.cacheFile} end
    local function readCandidate(candidate,row)
        if candidate.kind=="remote" then
            row.host=remoteHost(candidate.url)
            if not row.host then return nil,"invalid_remote_url" end
            if not pinConfigured then return nil,"pin_not_configured" end
            if not hashReady then return nil,"hash_unavailable" end
            if type(deps.request)~="function" then return nil,"request_unavailable" end
            -- APIs documentadas nao oferecem streaming/timeout/redirect policy: nao inventar opcoes.
            local ok,response=pcall(deps.request,{Url=candidate.url,Method="GET",Headers={Accept="text/plain"},Cookies={}})
            if not ok then return nil,"request_error" end
            if type(response)~="table" then return nil,"invalid_response" end
            row.httpStatus=type(response.StatusCode)=="number" and response.StatusCode or nil
            if row.httpStatus~=200 or response.Success==false then return nil,"http_rejected" end
            return response.Body
        end
        if not relativePath(candidate.path) then return nil,"invalid_local_path" end
        if candidate.kind=="cache" and (not pinConfigured or not hashReady) then
            return nil,pinConfigured and "hash_unavailable" or "pin_not_configured"
        end
        if type(deps.readfile)~="function" then return nil,"readfile_unavailable" end
        if type(deps.isfile)=="function" then
            local ok,exists=pcall(deps.isfile,candidate.path)
            if not ok then return nil,"file_probe_error" end
            if exists~=true then return nil,"file_missing" end
        end
        local ok,body=pcall(deps.readfile,candidate.path)
        if not ok then return nil,"file_read_error" end
        return body
    end
    local function prepare(candidate,row)
        local body,reason=readCandidate(candidate,row)
        if reason then return nil,reason end
        if type(body)~="string" then return nil,"body_not_string" end
        row.bytes=#body
        if #body<minBytes or #body>maxBytes then return nil,"size_rejected" end
        local nextCharacter=body:sub(#header+1,#header+1)
        if body:sub(1,#header)~=header or (nextCharacter~=" " and nextCharacter~="\r" and nextCharacter~="\n") then
            return nil,"version_header_rejected"
        end
        if hashReady then
            local ok,value=pcall(deps.hash,body,"sha256")
            local digest=ok and normalizeHash(value) or nil
            if not digest then return nil,"body_hash_failed" end
            row.sha256=digest
            if pinConfigured then
                if digest~=expected then return nil,"hash_mismatch" end
                row.integrity="sha256_pin_verified"
            else
                row.integrity="hash_observed_unpinned"
            end
        else
            row.integrity="unverified_local_no_hash"
        end
        -- Cada candidato e compilado individualmente. Um erro de compilacao permite o proximo.
        local ok,fn,compileError=pcall(deps.compile,body,"=Kitty_v5_8_3_"..candidate.kind)
        if not ok or type(fn)~="function" then
            row.compileError=textError(ok and compileError or fn)
            return nil,"compile_failed"
        end
        row.compiled=true
        return {body=body,fn=fn}
    end
    local function saveCache(body,row)
        if row.kind=="cache" then return {status="already_selected_cache"} end
        if row.integrity~="sha256_pin_verified" then return {status="skipped_unverified_source"} end
        if not relativePath(config.cacheFile) then return {status="invalid_cache_path"} end
        if type(deps.writefile)~="function" or type(deps.readfile)~="function" then
            return {status="cache_io_unavailable"}
        end
        local prefix=""
        local segments={};for part in config.cacheFile:gmatch("[^/]+") do segments[#segments+1]=part end
        for i=1,#segments-1 do
            prefix=prefix=="" and segments[i] or prefix.."/"..segments[i]
            if type(deps.isfolder)~="function" then return {status="folder_probe_unavailable"} end
            local ok,exists=pcall(deps.isfolder,prefix)
            if not ok or type(exists)~="boolean" then return {status="folder_probe_error"} end
            if not exists then
                if type(deps.makefolder)~="function" then return {status="makefolder_unavailable"} end
                local made,madeResult=pcall(deps.makefolder,prefix)
                if not made or madeResult==false then return {status="makefolder_error"} end
                local checked,nowExists=pcall(deps.isfolder,prefix)
                if not checked or nowExists~=true then return {status="folder_not_confirmed"} end
            end
        end
        -- writefile retorna nil normalmente. Sucesso e comparacao exata no readback.
        local wrote,writeResult=pcall(deps.writefile,config.cacheFile,body)
        if not wrote or writeResult==false then return {status="cache_write_error"} end
        local read,copy=pcall(deps.readfile,config.cacheFile)
        if not read or type(copy)~="string" then return {status="cache_readback_failed"} end
        if copy~=body then return {status="cache_readback_mismatch"} end
        return {status="readback_verified",path=config.cacheFile,bytes=#copy,sha256=row.sha256}
    end
    for _,candidate in ipairs(candidates) do
        local row={kind=candidate.kind,path=candidate.path}
        report.attempts[#report.attempts+1]=row
        local prepared,reason=prepare(candidate,row)
        if not prepared then
            row.status=reason
            note("Candidato "..candidate.kind..(candidate.path and " "..tostring(candidate.path) or "")..": "..tostring(reason))
        else
            row.status="selected";report.selected=row;report.executed=true
            note("Executando "..candidate.kind.." ("..row.integrity..").")
            -- Depois deste ponto nao se tenta outra fonte: o script pode ter produzido efeitos.
            local values=table.pack(pcall(prepared.fn,runtimeOptions))
            rawset(runtimeOptions,"mediaApiKey",nil)
            if not values[1] then
                row.status="runtime_failed";report.runtimeError=textError(values[2])
                note("O script iniciou e falhou. Nenhum fallback sera executado nesta chamada.")
                return fail("runtime_failed","O script iniciou e falhou: "..report.runtimeError..". Nenhum fallback foi executado.")
            end
            local returned={n=values.n-1}
            for i=2,values.n do returned[i-1]=values[i] end
            report.cache=saveCache(prepared.body,row)
            note("Cache: "..report.cache.status..".")
            row.status="executed";report.status="executed"
            return {ok=true,status="executed",values=returned,report=report}
        end
    end
    return fail("no_usable_source","Nenhuma fonte 5.8.3 passou leitura, identidade e compilacao; veja os diagnosticos acima.")
end
-- KITTY_TEST_END loader_core

local requestAdapter = type(request)=="function" and request
    or (type(http_request)=="function" and http_request)
    or (type(http)=="table" and type(http.request)=="function" and http.request)
local hashAdapter = type(crypt)=="table" and type(crypt.hash)=="function" and crypt.hash or nil
local result=KittyLoaderRun({priority=PRIORITY_MODE,remoteUrl=REMOTE_URL,expectedSha256=EXPECTED_SHA256,
    localFiles=LOCAL_FILES,cacheFile=CACHE_FILE,runtimeOptions=CALLER_OPTIONS},
    {compile=loadstring,request=requestAdapter,hash=hashAdapter,readfile=readfile,isfile=isfile,
    writefile=writefile,isfolder=isfolder,makefolder=makefolder,log=type(warn)=="function" and warn or print})
if not result.ok then error("[Kitty] "..result.message,0) end
return table.unpack(result.values,1,result.values.n)

