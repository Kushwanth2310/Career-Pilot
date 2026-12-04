
import { getCandidateProfile } from './candidates'
import { getJobs } from './jobs'
import { getPreferences } from './preferences'
import { getRecommendations } from './recommendations'

const CANDIDATE_ID = 1

export async function testCareerPilotAPI() {
  const results = {}

  try {
    results.profile = await getCandidateProfile(CANDIDATE_ID)
    console.log('PROFILE:', results.profile)
  } catch (error) {
    console.error('PROFILE ERROR:', error.message)
  }

  try {
    results.jobs = await getJobs(5, 0)
    console.log('JOBS:', results.jobs)
  } catch (error) {
    console.error('JOBS ERROR:', error.message)
  }

  try {
    results.preferences = await getPreferences(CANDIDATE_ID)
    console.log('PREFERENCES:', results.preferences)
  } catch (error) {
    console.error('PREFERENCES ERROR:', error.message)
  }

  try {
    results.recommendations = await getRecommendations(CANDIDATE_ID, 5)
    console.log('RECOMMENDATIONS:', results.recommendations)
  } catch (error) {
    console.error('RECOMMENDATIONS ERROR:', error.message)
  }

  return results
}
