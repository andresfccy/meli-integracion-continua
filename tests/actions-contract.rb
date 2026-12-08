# Check the provider wiring without requiring Docker or a remote account.
require 'yaml'
workflow = YAML.safe_load(File.read('.github/workflows/build-images.yml'), aliases: true)
def check(condition, message)
  abort(message) unless condition
end
triggers = workflow['on'] || workflow[true]
check(%w[push pull_request workflow_dispatch].all? { |key| triggers.key?(key) }, 'Preserve all existing triggers')
check(workflow['permissions'] == {'contents' => 'read'}, 'Use read-only repository permissions')
job = workflow.fetch('jobs').fetch('build')
steps = job.fetch('steps')
%w[build test smoke].each do |command|
  check(steps.any? { |step| step['run'] == "sh scripts/ci.sh #{command}" }, "Missing shared #{command} step")
end
cleanup = steps.find { |step| step['run'] == 'sh scripts/ci.sh cleanup' }
check(cleanup && cleanup['if'] == 'always()', 'Always clean up the isolated project')
artifact = steps.find { |step| step['uses'].to_s.start_with?('actions/upload-artifact@') }
check(artifact && artifact['if'] == 'always()', 'Retain evidence even after failure')
check(job.fetch('env').fetch('CI_PROJECT').start_with?('meli-check-'), 'Use disposable CI project prefix')
check(job['timeout-minutes'].is_a?(Integer) && job['timeout-minutes'] <= 30, 'Bound execution time')
check(steps.any? { |step| step['uses'].to_s.start_with?('actions/checkout@') }, 'Preserve checkout')
puts 'Actions provider contract passed'
runs = steps.map { |step| step['run'] }.compact
check(runs == %w[build test smoke cleanup].map { |command| "sh scripts/ci.sh #{command}" }, 'Preserve stage ordering')
check(steps.first.dig('with', 'persist-credentials') == false, 'Do not persist checkout credentials')
env = job.fetch('env')
check(env['CI_PROJECT'] == 'meli-check-gh-${{ github.run_id }}-${{ github.run_attempt }}', 'Isolate retries and runs')
check(env['WEB_PORT'] == '0', 'Avoid fixed host port collisions')
check(artifact.dig('with', 'path') == env['EVIDENCE_DIR'], 'Upload the actual evidence directory')
check(steps[1..3].all? { |step| !step.key?('if') && !step.key?('continue-on-error') }, 'Fail closed on unsuccessful stages')
puts 'Independent wiring probes passed'
# Job-level env is evaluated before a runner exists.
check(job.fetch('env').values.none? { |value| value.to_s.include?('runner.') }, 'Runner context is unavailable in job-level env')
