import jenkins.model.*
import hudson.security.*

def env = System.getenv()
def adminUser = env['JENKINS_ADMIN_USER'] ?: 'admin'
def adminPass = env['JENKINS_ADMIN_PASSWORD']

if (!adminPass) {
    println("JENKINS_ADMIN_PASSWORD is not set; skipping automatic admin creation.")
    return
}

def instance = Jenkins.getInstance()
def realm = new HudsonPrivateSecurityRealm(false)
if (realm.getUser(adminUser) == null) {
    realm.createAccount(adminUser, adminPass)
}
instance.setSecurityRealm(realm)

def strategy = new FullControlOnceLoggedInAuthorizationStrategy()
strategy.setAllowAnonymousRead(false)
instance.setAuthorizationStrategy(strategy)
instance.save()
