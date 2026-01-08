#JFM_hairCardTools.py
#Written by Seth Meshko
import random
import maya.cmds as cmds
import re
selectedHairCards = []
jointChainDirectionMedial = 'y'
jointChainDirectionLateral = 'x'
riggingSelection = 'RootJoint'


def distributeHairCards(*args):

    selectedVerts = cmds.ls(selection = True)
    #print('distributeHairCards(), the selectedVerts are: ' + str(selectedVerts))

    normalConstraintAimFloats = cmds.floatFieldGrp(normalConstraintAimValues, query=True, value=True)

    cmds.select(clear = True)
    for eachVert in selectedVerts:
        vertPostion = cmds.xform(eachVert, worldSpace = True, query = True, translation = True)
        print('distributeHairCards(), vertPosition is: ' + str(vertPostion))
        transformX = vertPostion[0]
        transformY = vertPostion[1]
        transformZ = vertPostion[2]
        randomInteger = random.randint(0, (len(selectedHairCards) - 1))
        uniqueInteger = random.randint(0, 1000000)
        print('distributeHairCards(), selectedHairCards is: ' + str(selectedHairCards))
        print('distributeHairCards(), the random_integer is: ' + str(randomInteger))
        cardToDupe = selectedHairCards[randomInteger]
        print('distributeHairCards(), the cardToDupe is: ' + cardToDupe)
        newHairCardMasterNull = cmds.duplicate(cardToDupe, upstreamNodes = True, name = cardToDupe + '_' + str(uniqueInteger))[0] #renameChildren = True, 
        newHairCardDescendents = cmds.listRelatives(newHairCardMasterNull, allDescendents = True, fullPath = True)
        for eachDescenent in newHairCardDescendents:
            print('distributeHairCards(), eachDescenent for rename is: ' + eachDescenent)
            removeFullPath = eachDescenent.split('|')[-1]
            newDescendentName = eachDescenent.replace(eachDescenent, removeFullPath + '_' + str(uniqueInteger))
            print('distributeHairCards(), the new name for eachDescenent is: ' + newDescendentName)
            cmds.rename(eachDescenent, newDescendentName)    


        hairCardRigChildren = cmds.listRelatives(newHairCardMasterNull, children = True, fullPath = True)
        for eachChild in hairCardRigChildren:
            if '_RootNull' in eachChild:
                hairCardRigNull = eachChild

        cmds.move(transformX, transformY, transformZ, hairCardRigNull, absolute = True)
        constraintTarget = eachVert.split('.')[0]
 
        cmds.geometryConstraint(constraintTarget, hairCardRigNull)
        cmds.normalConstraint(constraintTarget, hairCardRigNull, aimVector = [normalConstraintAimFloats[0], normalConstraintAimFloats[1], normalConstraintAimFloats[2]])



def createAttributes(objectForAttributes, attributeName, attributeValuesSet):
	#print('createAttributes(), the objectForAttributes is: : ' + objectForAttributes)
	#print('createAttributes(), the attributeName is: : ' + attributeName)
	#print('createAttributes(), the attributeValuesSet is: : ' + str(attributeValuesSet))

	for eachAttribute, eachAttributeValue in attributeValuesSet.items():
		#print('eachKey: ' + str(eachAttribute))#This is the value for each key in each list
		#print('eachValue: ' + str(eachAttributeValue))#This is the value for each key in each list
		if eachAttribute == 'attributeType':
			AttributeType = eachAttributeValue
		if eachAttribute == 'minValue':
			MinValue = eachAttributeValue
		if eachAttribute == 'maxValue':
			MaxValue = eachAttributeValue
		if eachAttribute == 'defaultValue':
			DefaultValue = eachAttributeValue

	#print('createAttributes() AttributeType is: ' + AttributeType)
	#print('createAttributes() MinValue is: ' + str(MinValue))
	#print('createAttributes() MaxValue is: ' + str(MaxValue))
	#print('createAttributes() DefaultValue is: ' + str(DefaultValue))
	cmds.select(objectForAttributes)
	if cmds.objExists(objectForAttributes + '.' + attributeName):
		#print('createAttributes(),' +  objectForAttributes + '.' + attributeName + 'exists, deleting')
		cmds.deleteAttr(objectForAttributes + '.' + attributeName)
	
	cmds.addAttr(longName = attributeName, attributeType = AttributeType, defaultValue = DefaultValue, keyable = True)


def createControlShape(controlJoint):
    control = cmds.duplicate(controlJoint, parentOnly = True,  name = controlJoint + '_CONTROL')[0]
    shapes = [] 
    for i in range(3):
        shape = cmds.circle(name = 'controlShape_' + str(i), constructionHistory = False)[0]
        if i == 1:
            cmds.rotate('90deg', 0, 0, shape)
        if i == 2:
            cmds.rotate(0, '90deg', 0, shape)
        #pointConstraint = cmds.pointConstraint(control, shape, maintainOffset = False)
        #cmds.delete(pointConstraint)
        cmds.makeIdentity(shape, rotate = True, translate = True, apply = True)
        shapes.append(shape)
    control = parentShapesUnderControl(control, shapes)
    return control


def createMathNode(nameOfNode, typeOfNode):
	#print('createMathNode(), nameOfNode is: ' + nameOfNode)
	#print('createMathNode(), typeOfNode is: ' + typeOfNode)
	mathNode = cmds.shadingNode(typeOfNode, asUtility = True, name = str(nameOfNode))

	return mathNode


def parentShapesUnderControl(controlJoint, shapes):
    #print('parentShapesUnderControl(), the controlJoint is: ' + str(controlJoint))
    i = 0
    for eachShape in shapes:
        #print('parentShapesUnderControl(), eachShape is: ' + eachShape)
        shapeSelection = cmds.listRelatives(eachShape, children = True, type = 'shape')[0]
        renamedShape = cmds.rename(shapeSelection, controlJoint + 'shape_' + str(i))
        cmds.parent(renamedShape, controlJoint, relative = True, shape = True)
        cmds.delete(eachShape)
        i = i+1
    return controlJoint



def createTargetRig(rigRoot):
    jointRoot = cmds.listRelatives(rigRoot, children = True,  type = 'joint')[0]
    targetRoot = cmds.duplicate(jointRoot, renameChildren = True, name = 'TARGET_' + jointRoot)[0]
    curlJoint = cmds.duplicate(jointRoot, parentOnly = True, renameChildren = True, name = 'CurlControl_' + jointRoot)[0]
    curlControl = createControlShape(curlJoint)

    driverMultDivNode = createMathNode(curlControl + '_Multiplier' + '_DriverMultDivNode', 'multiplyDivide')
    curlPrimaryControlAttributes = {'attributeType' : 'float', 'minValue' : -100, 'maxValue' : 100, 'defaultValue' : 1, 'keyable' : True}
    
    channels = ['X', 'Y', 'Z']
    for eachChannel in channels:
        createAttributes(curlControl, 'CurlMultiplyer_' + eachChannel, curlPrimaryControlAttributes)
    curlProgressionControlAttributes = {'attributeType' : 'float', 'minValue' : -100, 'maxValue' : 100, 'defaultValue' : 0, 'keyable' : True}
    for eachChannel in channels:
        createAttributes(curlControl, 'CurlProgressionMultiplyer_' + eachChannel, curlProgressionControlAttributes)

    connectionDict = {'.CurlMultiplyer_X' : ['X','.input1X'], '.CurlMultiplyer_Y' : ['Y','.input1Y'], '.CurlMultiplyer_Z' : ['Z', '.input1Z']}
    for eachKey, eachValue in connectionDict.items():
        cmds.connectAttr(curlControl + '.CurlMultiplyer_' + eachValue[0], driverMultDivNode + '.input1' + eachValue[1], force = True)
    
    connectionDict = {'.rotateX' : '.input2X', '.rotateY' : '.input2Y', '.rotateZ' : '.input2Z'}
    for eachKey, eachValue in connectionDict.items():
        cmds.connectAttr(curlControl + eachKey, driverMultDivNode + '.input2' + eachValue, force = True)
    
    skinJointChildren = cmds.listRelatives(jointRoot, allDescendents = True,  type = 'joint')
    skinJointChildren.append(jointRoot)
    skinJointChildren.reverse()
    targetJointChildren = cmds.listRelatives(targetRoot, allDescendents = True,  type = 'joint')
    targetJointChildren.append(targetRoot)
    targetJointChildren.reverse()
    targetJointsRenamed = []
    i = 0
    for eachJoint in targetJointChildren:
        targetJoint = cmds.rename(eachJoint, 'TARGET_' + skinJointChildren[i])
        targetJointsRenamed.append(targetJoint)
        i = i+1
         

    i = 0
    
    for eachJoint in targetJointsRenamed:
        print('createTargetRig(), eachJoint for setup is: ' + eachJoint)
        targetParent = cmds.listRelatives(eachJoint, parent = True)[0]
        if targetParent and 'Root' not in targetParent:  
            targetParentControl = targetParent + '_CONTROL'

        targetJointControl = createControlShape(eachJoint)

        bufferJoint = makeBufferJoint(targetJointControl)
        if cmds.objExists(targetParentControl):
             cmds.parent(bufferJoint, targetParentControl)
             
        rotationPlusMinusAverageNode = cmds.shadingNode('plusMinusAverage', asUtility = True, name = str(bufferJoint) + '_RotationPlusMinusAverageNode')
        cmds.connectAttr(driverMultDivNode + '.outputX', rotationPlusMinusAverageNode + '.input3D[0]' + '.input3Dx', force = True)
        cmds.connectAttr(driverMultDivNode + '.outputY', rotationPlusMinusAverageNode + '.input3D[0]' + '.input3Dy', force = True)
        cmds.connectAttr(driverMultDivNode + '.outputZ', rotationPlusMinusAverageNode + '.input3D[0]' + '.input3Dz', force = True)
    
        cmds.connectAttr(targetJointControl + '.rotateX', rotationPlusMinusAverageNode + '.input3D[1]' + '.input3Dx', force = True)
        cmds.connectAttr(targetJointControl + '.rotateY', rotationPlusMinusAverageNode + '.input3D[1]' + '.input3Dy', force = True)
        cmds.connectAttr(targetJointControl + '.rotateZ', rotationPlusMinusAverageNode + '.input3D[1]' + '.input3Dz', force = True)

        if i > 0:
            parentJoints = cmds.listRelatives(bufferJoint, fullPath = True)[0]
            print('createTargetRig(), the parent joints for this buffer joint are: ' + parentJoints)
            splitPath = parentJoints.split('|')
            print('createTargetRig(), the splitPath for this buffer joint is: ' + str(splitPath))
            previousBufferJoint = splitPath[-4]
            print('createTargetRig(), the previousBufferJoint is: ' + previousBufferJoint)

            connectionDict = {'.rotateX' : '.input3Dx', '.rotateY' : '.input3Dy', '.rotateZ' :  '.input3Dz'}
            for eachKey, eachValue in connectionDict.items():
                cmds.connectAttr(previousBufferJoint + eachKey, rotationPlusMinusAverageNode + '.input3D[0]' + eachValue, force = True)
            connectionDict = {'.CurlProgressionMultiplyer_X' : '.input3Dx', '.CurlProgressionMultiplyer_Y' : '.input3Dy', '.CurlProgressionMultiplyer_Z' :  '.input3Dz'}
            for eachKey, eachValue in connectionDict.items():
                cmds.connectAttr(curlControl + eachKey, rotationPlusMinusAverageNode + '.input3D[3]' + eachValue, force = True)

        cmds.connectAttr(rotationPlusMinusAverageNode + '.output3D' + 'x', bufferJoint + '.rotateX', force = True)
        cmds.connectAttr(rotationPlusMinusAverageNode + '.output3D' + 'y', bufferJoint + '.rotateY', force = True)
        cmds.connectAttr(rotationPlusMinusAverageNode + '.output3D' + 'z', bufferJoint + '.rotateZ', force = True)
        
        cmds.parentConstraint(targetJointControl, skinJointChildren[i])

        i = i+1
        


def createJoints(vertRange, surfaceName, jointChainDirection, jointChainNull):
    print('createJoints(), the jointChainDirection is: ' + jointChainDirection)
    jointChainList = []
    i = 0
    for eachVert in vertRange:
        vertPostion = cmds.xform(eachVert, worldSpace = True, query = True, translation = True)
        print('createJointChain(), vertPosition is: ' + str(vertPostion))
        transformX = vertPostion[0]
        transformY = vertPostion[1]
        transformZ = vertPostion[2]
        cmds.select(clear = True)
        newJoint = cmds.joint(position = (transformX, transformY, transformZ), radius = .25, name = surfaceName + '_' + jointChainDirection + '_Joint_'  + str(i))
        jointChainList.append(newJoint)
        cmds.parent(newJoint, jointChainNull)
        i = i+1
    return jointChainList


def createMedialJoints(*args):
    print('createMedialJoints(), the jointChainDirectionMedial is: ' + jointChainDirectionMedial)
    from importlib import reload

    selectedVerts = cmds.ls(orderedSelection = True)
    print("createMedialJoints(), the selectedVerts are: " + str(selectedVerts))
    
    vertRangeAndSurface = getVertRange(selectedVerts)
    vertRange = vertRangeAndSurface[0]
    surfaceName = vertRangeAndSurface[1]

    if cmds.objExists(surfaceName + '_JointChain_RootNull'):
        jointChainNull = surfaceName + '_JointChain_RootNull'
    else:
        jointChainNull = namedNull(surfaceName + '_JointChain_RootNull', surfaceName, False)
    
    jointChainList = createJoints(vertRange, surfaceName, 'medial', jointChainNull)
    stackJointOrder(jointChainList)


def createLateralJoints(*args):
    print('createLateralJoints(), the jointChainDirectionLateral is: ' + jointChainDirectionLateral)
    from importlib import reload
    selectedVerts = cmds.ls(orderedSelection = True)
    print("createLateralJoints(), the selectedVerts are: " + str(selectedVerts))
    vertRangeAndSurface = getVertRange(selectedVerts)
    vertRange = vertRangeAndSurface[0]
    surfaceName = vertRangeAndSurface[1]
    if '|' in surfaceName:
        renamedSurfaceName = surfaceName.replace('|', '_')
        surfaceName = renamedSurfaceName
                
    print('createLateralJoints(), the surfaceName is: ' + surfaceName)

    if cmds.objExists(surfaceName + '_JointChain_RootNull'):
        jointChainNull = surfaceName + '_JointChain_RootNull'
    else:
        jointChainNull = namedNull(surfaceName + 'JointChain_RootNull', surfaceName, False)

    jointChainList = createJoints(vertRange, surfaceName, 'lateral', jointChainNull)
    print('createLateralJoints(), the jointChainList is: ' + str(jointChainList))

    jointChainNullChildJoints = cmds.listRelatives(jointChainNull, allDescendents = True, type = 'joint')
    print('createLateralJoints(), the jointChainNullChildJoints is: ' + str(jointChainNullChildJoints))
    for eachJoint in jointChainNullChildJoints:
        print('createLateralJoints(), eachJoint in jointChainNullChildJoints is: ' + eachJoint)
        if 'RootJoint' in eachJoint:
            print('createLateralJoints(), RootJoint found in: ' + eachJoint)
            renameRoot = eachJoint.replace('medial', 'medial_lateral')
            eachJoint = cmds.rename(eachJoint, renameRoot)
            for eachNewJoint in jointChainList:
                print('createLateralJoints(), eachNewJoint in jointChainList is: ' + eachNewJoint)
                cmds.parent(eachNewJoint, eachJoint)


def getVertRange(selectedVerts):
    #If multiple verts that are in sequence are selected, maya will return a range rather than each vert, so this restructures that for a complete list
    import re
    vertRange = []
    for eachVert in selectedVerts:
        surfaceName = eachVert.split('.')[0]
        if ':' in eachVert:
            vertRangeIsolatedString = eachVert.split(surfaceName + '.vtx')[1]
            print('createJointChain(), the vertRangeIsolated is: ' + vertRangeIsolatedString)
            charactersToRemove = ['[', ']']
            for eachChar in charactersToRemove:
                vertRangeIsolatedString = vertRangeIsolatedString.replace(eachChar, "")
            print('createJointChain(), the vertRangeIsolated is: ' + vertRangeIsolatedString)
            rangeList = re.split(r'[:]', vertRangeIsolatedString)
            print('createJointChain(), the rangeString is: ' + str(rangeList))

            lowerNumber = int(rangeList[0])
            higherNumber = int(rangeList[-1])
            print('createJointChain(), the range of verts is: ' + str(lowerNumber) + ', ' + str(higherNumber))
            vertIntRange = list(range(lowerNumber, higherNumber + 1))
            print('createJointChain(), the range list is: ' + str(vertIntRange))
            for eachNumber in vertIntRange:
                vertRange.append(surfaceName + '.vtx[' + str(eachNumber) + ']')
        else:
            vertRange.append(eachVert)
    
    print('createJointChain(), vertRange is: ' + str(vertRange))
    return(vertRange, surfaceName)   


def makeBufferJoint(joint):
	#print('makeBufferJoint(), the makeBufferJoint is: ' + str(makeBufferJoint))
	cmds.select(clear = True)	
	bufferJoint = cmds.duplicate(joint, parentOnly = True, name = str(joint) + '_BufferJoint')[0]	
	print('makeBufferJoint(), the bufferJoint is: ' + str(bufferJoint))
	cmds.parent(joint, bufferJoint)

	return bufferJoint


def namedNull(nameOfNull, snapToObject, freezeTransforms = True):
	cmds.select(clear = True)
	null = cmds.group(empty = True, name = nameOfNull)
	if freezeTransforms == True:
		snapToObj(snapToObject, null, True)
	else:
		snapToObj(snapToObject, null, False)
	return null


def renameHairCards(*args):
    selectedCards = cmds.ls(selection = True)
    print(selectedCards)
    startNumberSequence = cmds.intField("startNumberIntField", query = True, value = True)
    enteredText = cmds.textField(hairCardName, query=True, text=True)
    print('renameHairCards(), the hairCardNameTextField is ' + enteredText)
    i = startNumberSequence
    for eachCard in selectedCards:
        print('renameHairCards(), eachCard is ' + eachCard)
        cmds.rename(eachCard, enteredText + str(i))
        i = i + 1


def setCurlMultipliers(*args):
    rigNull = cmds.ls(selection = True)[0]
    rigNullChildren = cmds.listRelatives(rigNull, allDescendents = True, type = 'joint')
    controls = []
    for eachChild in rigNullChildren:
         if 'CONTROL' in eachChild and 'RootJoint' not in eachChild:
              controls.append(eachChild)
    
    for eachControl in controls:
        cmds.setAttr(eachControl, '.CurlMultiplyer_X', curlMultipliers[0])
        cmds.setAttr(eachControl, '.CurlMultiplyer_X', curlMultipliers[1])
        cmds.setAttr(eachControl, '.CurlMultiplyer_X', curlMultipliers[2])


def setProgressiveCurlMultipliers(*args):
    rigNull = cmds.ls(selection = True)[0]
    rigNullChildren = cmds.listRelatives(rigNull, allDescendents = True, type = 'joint')
    controls = []
    for eachChild in rigNullChildren:
         if 'CONTROL' in eachChild and 'RootJoint' not in eachChild:
              controls.append(eachChild)
    
    currentCurveValueX = cmds.getAttr(controls[0] + '.CurlMultiplyer_X')
    currentCurveValueY = cmds.getAttr(controls[0] + '.CurlMultiplyer_Y')
    currentCurveValueZ = cmds.getAttr(controls[0] + '.CurlMultiplyer_Z')
    
    progressiveCurveValueX = currentCurveValueX
    progressiveCurveValueY = currentCurveValueY
    progressiveCurveValueZ = currentCurveValueZ
    for eachControl in controls:
        progressiveCurveValueX = progressiveCurveValueX + curlMultipliers[0]
        progressiveCurveValueY = progressiveCurveValueY + curlMultipliers[1]
        progressiveCurveValueZ = progressiveCurveValueZ + curlMultipliers[2]
        cmds.setAttr(eachControl, '.CurlMultiplyer_X', progressiveCurveValueX)
        cmds.setAttr(eachControl, '.CurlMultiplyer_Y', progressiveCurveValueY)
        cmds.setAttr(eachControl, '.CurlMultiplyer_Z', progressiveCurveValueZ)
     

def setupRigCurl(*args):
    rigNull = cmds.ls(selection = True)
    createTargetRig(rigNull)

def selectRigging(*args):
    print('selectRigging(), initialized')
    masterNullSelection = cmds.ls(selection = True)
    global riggingSelection
    if masterNullSelection:
        print('selectRigging(), selection exists, clearing selection')
        cmds.select(clear = True)
        i = 0
        for eachMasterNull in masterNullSelection:
            descendentList = cmds.listRelatives(eachMasterNull, allDescendents = True)
            for eachDescendent in descendentList:
                print('selectRigging(), eachDescendent is: ' + str(eachDescendent))
                print('selectRigging(), riggingSelection is: ' + riggingSelection)
                if riggingSelection in eachDescendent:
                    print('selectRigging(), ' + riggingSelection + 'found in: ' + eachDescendent)
                    hasSelection = cmds.ls(selection = True)
                    if hasSelection:
                        cmds.select(eachDescendent, add = True)
                    else:
                        cmds.select(eachDescendent)



def setJointChainDirectionMedial(direction):
    global jointChainDirectionMedial
    jointChainDirectionMedial = direction
    print('setJointChainDirection(), the joint chain direction is:' + direction)


def setJointChainDirectionLateral(direction):
    global jointChainDirectionLateral
    jointChainDirectionLateral = direction
    print('setJointChainDirection(), the joint chain direction is:' + direction)


def setRiggingSelection(typeOfSelection):
    global riggingSelection
    riggingSelection = typeOfSelection
    print('setRiggingSelection(), the setRiggingSelection:' + typeOfSelection)


def setStartNumberSequence(startNumber):
    global startNumberSequence
    startNumberSequence = startNumber
    print('setStartNumberSequence(), the startNumberSequence:' + startNumber)


def skinCard(*args):
    fallOffValue = cmds.floatField('fallOffRate', query=True, value=True)

    selection = cmds.ls(selection = True)
    if len(selection) != 2:
        print('skinCard(), Select the joint root and the card to be skinned.')
    else:
        cardSelected = False
        rootJointSelected = False
        for eachItem in selection:
                objectType = cmds.objectType(eachItem)
                print('skinCard(), The objectType is: ' + objectType)
                if objectType == 'transform':
                    hairCardChildren = cmds.listRelatives(eachItem, allDescendents = True)
                    print('skinCard(), The hairCardChildren is: ' + str(hairCardChildren))
                    if len(hairCardChildren) == 1:
                        childObjectType = cmds.objectType(hairCardChildren[0])
                        print('skinCard(), The childObjectType is: ' + str(childObjectType))
                        if childObjectType == 'mesh':
                            cardSelected = True
                            print('skinCard(), cardSelected is: ' + str(cardSelected))
                            skinnedMesh = eachItem
                    else:
                        print('skinCard(), Select exactly one hair card along with the root joint')
                if objectType == 'joint':
                    if 'RootJoint' in eachItem:
                        rootJoint = eachItem
                        rootJointSelected = True
                        print('skinCard(), rootJointSelected is: ' + str(rootJointSelected))
                        rootJointChildren = cmds.listRelatives(eachItem, allDescendents = True, type = 'joint')
                    else:
                        print('skinCard(), Select the Root Joint.')   
        
        if cardSelected and rootJointSelected:
            RootJointNull = cmds.listRelatives(rootJoint, parent = True, fullPath = True)[0]
            objectsToGroup = [RootJointNull, skinnedMesh]
            cmds.group(objectsToGroup, name = skinnedMesh + '_HairCardNull')
            cmds.skinCluster(rootJointChildren, skinnedMesh, dropoffRate = fallOffValue, bindMethod = 1)

        
def snapToObj(target, objToSnap, freezeTransforms = True, orientToObject = False):
	print('snapToObj(), the target object is: ' + str(target))
	print('snapToObj(), the object to snap is: ' + str(objToSnap))
	if orientToObject:
		tempConstraint = cmds.parentConstraint(target, objToSnap, maintainOffset = False)
	else:
		tempConstraint = cmds.pointConstraint(target, objToSnap, maintainOffset = False)
	cmds.delete(tempConstraint)
	if freezeTransforms == True:
		cmds.makeIdentity(objToSnap, apply = True, translate = True, rotate = True, scale = True)  #Freeze Transforms
          

def stackJointOrder(jointChainList):
    print('stackJointOrder(), the jointChainList: ' + str(jointChainList))
    if jointChainDirectionMedial == 'x':
        jointChainDirection = 0
    if jointChainDirectionMedial == 'y':
        jointChainDirection = 1
    if jointChainDirectionMedial == 'z':
        jointChainDirection = 2
    #stacking the joints up in directional order
    
    jointAndPositionList = []
    for eachJoint in jointChainList:
        jointPosition = round(cmds.xform(eachJoint, objectSpace = True, query = True, translation = True)[jointChainDirection], 2)
        jointAndPositionList.append((eachJoint, jointPosition))

    print('stackJointOrder(), jointAndPositionList is : ' + str(jointAndPositionList))
    jointPositionListSorted = sorted(jointAndPositionList, key=lambda x: x[1])
    sortedJoints = [jointName for jointName, jointPosition in jointPositionListSorted]
    print('stackJointOrder(), sortedJoints is : ' + str(sortedJoints))
    
    i = 0
    while i < len(sortedJoints) - 1:
            cmds.parent(sortedJoints[i + 1], sortedJoints[i])
            i = i+1

    i = 0
    for eachJoint in sortedJoints:
        name = eachJoint.split('_Joint')[0]
        if i == 0:    
            cmds.rename(eachJoint, name + '_RootJoint')
        if i > 1:
            cmds.rename(eachJoint, name + '_Joint_' + str(i))
        i = i+1


def storeHairCards(*args):
    global selectedHairCards
    selectedHairCards = cmds.ls(selection = True)
    print(selectedHairCards)
    selectedHairCardLength = len(selectedHairCards)
    print(selectedHairCardLength)
    for eachCard in selectedHairCards:
        if 'Null' not in eachCard:
            print('storeHairCards(), All of your selections have to be hair card rig setups.') 




windowID = 'hairCardTools'

if cmds.window(windowID, exists=True):
    cmds.deleteUI(windowID)

cmds.window(windowID, title='Hair Card Tools', sizeable=True, width = 500)

#___________________________________________Tab1___________________________________________



tabs = cmds.tabLayout(innerMarginWidth=5, innerMarginHeight=5)

tabChild1 = cmds.rowColumnLayout(numberOfColumns=1, columnWidth=[(1,500)], columnOffset=[(1,'both', 3)])
hairCardName = cmds.textField('hairCardNameTextfield', text = 'Hair Card Name')
startNumberSequence = cmds.intField("startNumberIntField", value = 1)
cmds.button(label = 'Rename Haircards', command = renameHairCards)
cmds.separator(h=10, style='none')

cmds.setParent('..')

#___________________________________________End_Tab1___________________________________________
#___________________________________________Start_Tab2___________________________________________


tabChild2 = cmds.rowColumnLayout(numberOfColumns=1, columnWidth=[(1,500)], columnOffset=[(1,'both', 3)])
cmds.rowColumnLayout(numberOfColumns=2, columnWidth=[(1,250), (2,250)], columnOffset=[(1,'right', 3)])
jointChainDirectionMedialOption = cmds.optionMenu(label='Joint Chain Direction, Medial', changeCommand=setJointChainDirectionMedial)
cmds.menuItem(label='x')
cmds.menuItem(label='y')
cmds.menuItem(label='z')
cmds.button(label = 'Create Medial Joint Chain', command = createMedialJoints)


jointChainDirectionLateralOption = cmds.optionMenu(label='Joint Chain Direction, Lateral', changeCommand=setJointChainDirectionLateral)
cmds.menuItem(label='x')
cmds.menuItem(label='y')
cmds.menuItem(label='z')
cmds.button(label = 'Create Lateral Joints', command = createLateralJoints)
cmds.separator(h=20, style='none')
cmds.setParent('..')

cmds.text(label = 'fall off Rate')
fallOffRateFloatField = cmds.floatField('fallOffRate', value=.5)
cmds.separator(h=20, style='none')

cmds.text(label = 'select the joint root and the card')
cmds.button(label = 'Skin Card', command = skinCard) 
cmds.separator(h=20, style='none')

cmds.text(label = 'select the joint root and the card')
cmds.button(label = 'Rig Curl', command = setupRigCurl)
cmds.separator(h=20, style='none')
curlMultipliers = cmds.floatFieldGrp(numberOfFields=3, label='Curl Multiplier Values', value1=1.0, value2=1.0, value3=1.0)
cmds.button(label = 'Set Curl Multiplier', command = setCurlMultipliers)
cmds.separator(h=20, style='none')
progressiveCurlMultipliers = cmds.floatFieldGrp(numberOfFields=3, label='Progressive Curl Multiplier Values', value1=0.0, value2=0.0, value3=0.0)
cmds.button(label = 'Set Progressive Curl Multiplier', command = setProgressiveCurlMultipliers)
cmds.separator(h=20, style='none')
cmds.setParent('..')

#___________________________________________End_Tab2___________________________________________
#___________________________________________Start_Tab3___________________________________________

tabChild3 = cmds.rowColumnLayout(numberOfColumns=1, columnWidth=[(1,500)], columnOffset=[(1,'both', 3)])

#cmds.rowColumnLayout(numberOfColumns=4, columnWidth=[(1,150), (2,150), (3,10), (4,100)], columnOffset=[(1,'right', 3)])

cmds.separator(h=10, style='none')
cmds.button(label = 'Store Hair Card Selection', command = storeHairCards)
cmds.separator(h=20, style='none')

normalConstraintAimValues = cmds.floatFieldGrp(numberOfFields=3, label='Normal Constraint Aim Vector', value1=0.0, value2=0.0, value3=0.1)
cmds.button(label = 'Distribute Hair Cards', command = distributeHairCards)
cmds.separator(h=20, style='none')

riggingSelection = cmds.optionMenu(label='Select Rigging Type', changeCommand=setRiggingSelection)
cmds.menuItem(label='RootNull')
cmds.menuItem(label='RootJoint')
cmds.menuItem(label='medial')
cmds.menuItem(label='lateral')
cmds.button(label = 'Select Rigging Type', command = selectRigging)
cmds.setParent('..')

#___________________________________________End_Tab3___________________________________________


cmds.tabLayout(tabs, edit=True, tabLabel=((tabChild1, 'Hair Card Creation'), (tabChild2, 'Hair Card Rigging'),  (tabChild3, 'Hair Card Distribution')) )





cmds.showWindow()
cmds.optionMenu(jointChainDirectionMedialOption, edit=True, select=2)
cmds.optionMenu(jointChainDirectionLateralOption, edit=True, select=1)

