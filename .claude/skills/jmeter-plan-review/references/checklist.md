# Checklist by rule

## timeouts
A sampler with no timeout waits forever when the server hangs. Threads pile up and the measured throughput is wrong. Start with connect 5000 ms and response 30000 ms, then tune to the SLA.

## assertions
Without an assertion, an error page returned with status 200 counts as a pass. Add a Response Assertion on the status code and on one stable text in the body.

## ramp_up
Starting more than 10 users per second is a spike test. If the goal is a load test, set ramp-up so that each second adds at most 5 to 10 users.

## heavy_listener
View Results Tree and View Results in Table keep every response in memory. Disable them for real runs and write a .jtl file with `jmeter -n -t plan.jmx -l result.jtl`.

## hardcoded_secret
Move the value to a property, `${__P(password)}`, and pass it with `-Jpassword=...` from the CI secret store. Rotate the exposed credential.

## think_time
Without a timer each thread sends requests as fast as it can, so one thread does not equal one user. Add a Uniform Random Timer, for example 1000 ms plus or minus 500 ms.
